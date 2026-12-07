import os
import re
import json
import requests
from datetime import datetime, timedelta

LLM_API_KEY = os.getenv("LLM_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL", "openai/gpt-oss-20b")
LLM_URL = os.getenv("LLM_URL", "https://api.groq.com/openai/v1/chat/completions")
MAX_PASOS = 6

_prod = _tick = _cortes = None


def configurar_datos(productos_col, tickets_col, cortes_col):
    global _prod, _tick, _cortes
    _prod, _tick, _cortes = productos_col, tickets_col, cortes_col


def _num(v):
    try:
        return float(v or 0)
    except (ValueError, TypeError):
        return 0.0


def _desde(dias, defecto):
    try:
        dias = min(90, max(1, int(dias)))
    except (ValueError, TypeError):
        dias = defecto
    return (datetime.utcnow() - timedelta(days=dias)).strftime("%Y-%m-%d %H:%M:%S")


# ---------------- Herramientas que el agente decide usar ----------------
def stock_critico(umbral=5):
    try:
        umbral = int(umbral)
    except (ValueError, TypeError):
        umbral = 5
    base = {"activo": {"$ne": False}}
    bajos = _prod.find({**base, "inventario": {"$lte": umbral}}, {"nombre": 1, "inventario": 1}).sort("inventario", 1).limit(25)
    rech = _prod.find({**base, "prueba_calidad_aprobada": False}, {"nombre": 1}).limit(10)
    return {"bajo_stock": [{"id": str(p["_id"]), "nombre": p.get("nombre"), "stock": p.get("inventario")} for p in bajos],
            "calidad_rechazada": [p.get("nombre") for p in rech]}


def ventas_recientes(dias=7):
    pipe = [{"$match": {"tipo": "VENTA", "fecha": {"$gte": _desde(dias, 7)}}},
            {"$group": {"_id": "$producto_id", "nombre": {"$first": "$nombre_producto"},
                        "unidades": {"$sum": "$cantidad"}, "importe": {"$sum": "$total"}}},
            {"$sort": {"unidades": -1}}, {"$limit": 15}]
    salida = []
    for g in _tick.aggregate(pipe):
        p = _prod.find_one({"_id": g["_id"]}, {"inventario": 1}) or {}
        salida.append({"id": g["_id"], "nombre": g.get("nombre"), "unidades_vendidas": g["unidades"],
                       "importe": round(_num(g["importe"]), 2), "stock_actual": p.get("inventario")})
    return {"productos_mas_vendidos": salida}


def cortes_con_diferencia(minimo=50):
    minimo = _num(minimo) or 50
    cuenta, malos, revisados = {}, [], 0
    # Solo cortes conciliados por el Encargado (la app siempre manda $0 contado) o hechos en la web
    for c in _cortes.find({"$or": [{"conciliado": True}, {"origen": "web"}]}).sort("fecha_corte", -1).limit(200):
        revisados += 1
        dif = _num(c.get("diferencia")) if c.get("diferencia") is not None else _num(c.get("monto_efectivo_declarado")) - _num(c.get("total_calculado"))
        if abs(dif) > minimo:
            emp = c.get("usuario_nombre") or c.get("usuario_correo") or "Desconocido"
            cuenta[emp] = cuenta.get(emp, 0) + 1
            malos.append({"empleado": emp, "fecha": c.get("fecha_corte"), "diferencia": round(dif, 2),
                          "tipo": "sobrante" if dif > 0 else "faltante"})
    return {"cortes_revisados": revisados, "cortes_con_diferencia": malos[:20], "conteo_por_empleado": cuenta}


def conciliacion_cortes(dias=30):
    """Compara lo que reportó la app (ventas normales) con lo que contó el Encargado."""
    por = {}
    for c in _cortes.find({"conciliado": True, "fecha_corte": {"$gte": _desde(dias, 30)}}):
        emp = c.get("usuario_nombre") or c.get("usuario_correo") or "Desconocido"
        app, cont = _num(c.get("total_calculado")), _num(c.get("monto_efectivo_declarado"))
        d = por.setdefault(emp, {"cortes": 0, "app_reporto": 0.0, "encargado_conto": 0.0, "diferencia": 0.0, "cortes_con_diferencia": 0})
        d["cortes"] += 1; d["app_reporto"] += app; d["encargado_conto"] += cont; d["diferencia"] += cont - app
        if abs(cont - app) >= 1:
            d["cortes_con_diferencia"] += 1
    pend = list(_cortes.find({"usuario_rol": {"$ne": "Encargado"}, "origen": {"$ne": "web"},
                              "conciliado": {"$ne": True}, "total_calculado": {"$gt": 0}}).sort("fecha_corte", 1))
    return {"por_empleado": {k: {a: round(b, 2) for a, b in v.items()} for k, v in por.items()},
            "pendientes_de_conciliar": {"cortes": len(pend), "total_app": round(sum(_num(c.get("total_calculado")) for c in pend), 2),
                                        "mas_antiguo": pend[0].get("fecha_corte") if pend else None}}


def consumo_propio(dias=30):
    pipe = [{"$match": {"tipo": "CONSUMO_PROPIO", "fecha": {"$gte": _desde(dias, 30)}}},
            {"$group": {"_id": {"correo": "$vendedor_correo", "origen": {"$ifNull": ["$origen", "app"]}},
                        "unidades": {"$sum": "$cantidad"}, "valor": {"$sum": "$costo_real"}}},
            {"$sort": {"valor": -1}}, {"$limit": 20}]
    return {"consumo_propio": [{"correo": g["_id"]["correo"], "origen": g["_id"]["origen"],
                                "unidades": g["unidades"], "valor": round(_num(g["valor"]), 2)} for g in _tick.aggregate(pipe)]}


def detalle_empleado(correo=""):
    filtro = {"$regex": f"^{re.escape(str(correo))}$", "$options": "i"}
    cortes = [{"fecha": c.get("fecha_corte"), "calculado": c.get("total_calculado"),
               "declarado": c.get("monto_efectivo_declarado"), "diferencia": c.get("diferencia")}
              for c in _cortes.find({"usuario_correo": filtro}).sort("fecha_corte", -1).limit(10)]
    ventas = list(_tick.aggregate([{"$match": {"vendedor_correo": filtro, "tipo": "VENTA", "fecha": {"$gte": _desde(30, 30)}}},
                                   {"$group": {"_id": None, "total": {"$sum": "$total"}, "tickets": {"$sum": 1}}}]))
    return {"ultimos_cortes": cortes, "ventas_30_dias": ventas[0] if ventas else {"total": 0, "tickets": 0}}


HERRAMIENTAS = {
    "stock_critico": (stock_critico, "Productos con poco stock y productos con calidad rechazada.",
                      {"umbral": {"type": "integer", "description": "Stock máximo considerado bajo (por defecto 5)"}}),
    "ventas_recientes": (ventas_recientes, "Productos más vendidos en los últimos días, con su stock actual.",
                         {"dias": {"type": "integer", "description": "Días hacia atrás (1 a 90, por defecto 7)"}}),
    "cortes_con_diferencia": (cortes_con_diferencia, "Cortes de caja donde el efectivo contado no coincide con lo calculado.",
                              {"minimo": {"type": "number", "description": "Diferencia mínima en pesos (por defecto 50)"}}),
    "conciliacion_cortes": (conciliacion_cortes, "Compara lo que reportó la app en ventas normales con lo que contó el Encargado, por empleado, y cuántos cortes siguen sin conciliar.",
                            {"dias": {"type": "integer", "description": "Días hacia atrás (por defecto 30)"}}),
    "consumo_propio": (consumo_propio, "Consumo propio por persona y origen (web o app).",
                       {"dias": {"type": "integer", "description": "Días hacia atrás (por defecto 30)"}}),
    "detalle_empleado": (detalle_empleado, "Últimos cortes y ventas de un empleado, por su correo.",
                         {"correo": {"type": "string", "description": "Correo del empleado"}}),
}
TOOLS = [{"type": "function", "function": {"name": n, "description": d,
          "parameters": {"type": "object", "properties": p}}} for n, (_, d, p) in HERRAMIENTAS.items()]

SISTEMA = (
    "Eres el agente auditor de una tiendita. Cómo funciona la caja: el corte de cada empleado lo hace la app de forma "
    "automática y reporta el total de ventas normales; el Encargado cuenta el efectivo y lo concilia en la web. "
    "Un faltante o sobrante solo es real al comparar lo que reportó la app con lo que contó el Encargado "
    "(herramienta conciliacion_cortes); los cortes sin conciliar NO son faltantes, solo pendientes. "
    "Revisa siempre esa comparación, los empleados con diferencias repetidas y cuántos cortes llevan días sin conciliar. "
    "Investiga por tu cuenta con las herramientas: "
    "empieza por lo que necesites y profundiza si algo llama la atención (por ejemplo, un faltante "
    "repetido de un empleado, o un producto muy vendido con poco stock). Usa solo hechos que hayas "
    "obtenido de las herramientas. Cuando termines, responde SOLO un JSON: "
    '{"inventario":[{"severidad":"alta|media|baja","detalle":"...","recomendacion":"..."}],"caja":[...]}. '
    "Español sencillo para el dueño, máximo 12 hallazgos por área, recomendaciones de una acción. "
    "Si no hay problemas en un área, deja la lista vacía."
)


def _llm(mensajes, herramientas=True):
    cuerpo = {"model": LLM_MODEL, "messages": mensajes, "temperature": 0}
    if herramientas:
        cuerpo.update({"tools": TOOLS, "tool_choice": "auto"})
    r = requests.post(LLM_URL, headers={"Authorization": f"Bearer {LLM_API_KEY}"}, json=cuerpo, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"IA {r.status_code}: {r.text[:200]}")
    return r.json()["choices"][0]["message"]


def _parsear(texto):
    datos = json.loads((texto or "").replace("```json", "").replace("```", "").strip())
    salida = {}
    for area in ("inventario", "caja"):
        lista = []
        for h in (datos.get(area) or [])[:12]:
            sev = h.get("severidad") if h.get("severidad") in ("alta", "media", "baja") else "media"
            lista.append({"area": area, "severidad": sev, "detalle": str(h.get("detalle", ""))[:200],
                          "recomendacion": str(h.get("recomendacion", ""))[:200]})
        salida[area] = lista
    return salida


def ejecutar(reglas_inv, reglas_caja):
    """Corre el agente. Si la IA falla, devuelve el análisis por reglas fijas."""
    pasos = []
    try:
        if not LLM_API_KEY or _prod is None:
            raise RuntimeError("Agente IA sin configurar")
        msgs = [{"role": "system", "content": SISTEMA}, {"role": "user", "content": "Haz la auditoría de hoy."}]
        for _ in range(MAX_PASOS):
            m = _llm(msgs)
            llamadas = m.get("tool_calls") or []
            if not llamadas:
                return {"modo": "agente", "pasos": pasos, **_parsear(m.get("content"))}
            msgs.append({"role": "assistant", "content": m.get("content") or "", "tool_calls": llamadas})
            for ll in llamadas:
                nombre = ll["function"]["name"]
                try:
                    args = json.loads(ll["function"].get("arguments") or "{}")
                except ValueError:
                    args = {}
                pasos.append(f"{nombre}({', '.join(f'{k}={v}' for k, v in args.items())})")
                try:
                    res = HERRAMIENTAS[nombre][0](**args)
                except Exception as e:
                    res = {"error": str(e)}
                msgs.append({"role": "tool", "tool_call_id": ll["id"],
                             "content": json.dumps(res, default=str, ensure_ascii=False)[:6000]})
        msgs.append({"role": "user", "content": "Ya no puedes consultar más. Responde ahora el JSON final."})
        return {"modo": "agente", "pasos": pasos, **_parsear(_llm(msgs, herramientas=False).get("content"))}
    except Exception as e:
        print(f"Agente IA falló, se usan reglas: {type(e).__name__}: {e}")
        return {"modo": "reglas", "pasos": pasos, "inventario": reglas_inv, "caja": reglas_caja}