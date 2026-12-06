import re
from datetime import datetime, timedelta
from typing import List
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field


def ahora():
    return datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")


def num(v):
    try:
        return float(v or 0)
    except (ValueError, TypeError):
        return 0.0


class Item(BaseModel):
    producto_id: str
    cantidad: int = Field(..., ge=1, le=1000)


class MovimientoRequest(BaseModel):
    items: List[Item]
    motivo: str = Field("Consumo del encargado", max_length=120)


class CorteRequest(BaseModel):
    monto_efectivo_declarado: float = Field(..., ge=0)


def crear_router(productos_col, tickets_col, cortes_col, verificar_encargado):
    router = APIRouter(prefix="/encargado", tags=["Encargado"])

    def juntar(items):
        d = {}
        for it in items:
            d[it.producto_id] = d.get(it.producto_id, 0) + it.cantidad
        return d

    def descontar(items):
        """Descuenta stock de forma atómica; si algo falla, devuelve lo descontado."""
        hechos = []
        try:
            for pid, cant in items.items():
                r = productos_col.update_one(
                    {"_id": pid, "activo": {"$ne": False}, "inventario": {"$gte": cant}},
                    {"$inc": {"inventario": -cant}})
                if r.modified_count == 0:
                    p = productos_col.find_one({"_id": pid}, {"nombre": 1, "inventario": 1})
                    if not p:
                        raise HTTPException(404, f"Producto {pid} no encontrado.")
                    raise HTTPException(400, f"Solo quedan {p.get('inventario', 0)} unidades de {p.get('nombre')}.")
                hechos.append((pid, cant))
        except Exception:
            for pid, cant in hechos:
                productos_col.update_one({"_id": pid}, {"$inc": {"inventario": cant}})
            raise

    def registrar(datos: MovimientoRequest, tipo: str, admin: dict):
        if not datos.items:
            raise HTTPException(400, "El carrito está vacío.")
        items = juntar(datos.items)
        descontar(items)
        fecha = ahora()
        total = 0.0
        stock = {}
        for pid, cant in items.items():
            p = productos_col.find_one({"_id": pid}) or {}
            importe = num(p.get("precio_venta")) * cant
            total += importe
            doc = {
                "producto_id": pid, "nombre_producto": p.get("nombre", ""), "cantidad": cant,
                "precio_unitario": num(p.get("precio_venta")),
                "total": importe if tipo == "VENTA" else 0.0,
                "vendedor_correo": admin.get("correo"), "tipo": tipo, "origen": "web",
                "procesado_en_corte": tipo != "VENTA",
                "fecha_str": fecha[:10], "fecha": fecha,
            }
            if tipo == "CONSUMO_PROPIO":
                doc["costo_real"] = importe
                doc["motivo"] = datos.motivo
            tickets_col.insert_one(doc)
            stock[p.get("nombre") or pid] = p.get("inventario")
        return total, stock

    def rx(correo):
        return {"$regex": f"^{re.escape(correo or '')}$", "$options": "i"}

    def pendientes(correo):
        """Movimientos del Encargado sin cortar + consumo propio de empleados (app) desde el último corte."""
        propios = list(tickets_col.find({
            "vendedor_correo": rx(correo),
            "tipo": {"$in": ["VENTA", "CONSUMO_PROPIO"]},
            "corte_encargado_id": {"$exists": False},
        }))
        ultimo = next(iter(cortes_col.find({"usuario_correo": rx(correo), "origen": "web"})
                           .sort("fecha_corte", -1).limit(1)), None)
        desde = ultimo["fecha_corte"] if ultimo else (datetime.utcnow() - timedelta(days=30)).strftime("%Y-%m-%d %H:%M:%S")
        otros = [t for t in tickets_col.find({
            "tipo": "CONSUMO_PROPIO", "origen": {"$ne": "web"},
            "corte_encargado_id": {"$exists": False}, "fecha": {"$gte": desde},
        }) if (t.get("vendedor_correo") or "").lower() != (correo or "").lower()]
        unicos = {t["_id"]: t for t in propios + otros}
        return list(unicos.values())

    def resumir(tickets):
        def valor(t):
            return num(t.get("costo_real")) or num(t.get("precio_unitario")) * num(t.get("cantidad"))
        ventas = [t for t in tickets if t.get("tipo") == "VENTA"]
        cons = [t for t in tickets if t.get("tipo") == "CONSUMO_PROPIO"]
        web = [t for t in cons if t.get("origen") == "web"]
        app = [t for t in cons if t.get("origen") != "web"]
        agrupa = lambda ts: {"unidades": int(sum(num(t.get("cantidad")) for t in ts)),
                             "valor": round(sum(valor(t) for t in ts), 2)}
        ventas_total = round(sum(num(t.get("total")) for t in ventas), 2)
        cw, ca = agrupa(web), agrupa(app)
        return {"ventas": {"num": len(ventas), "total": ventas_total},
                "consumo_web": cw, "consumo_app": ca,
                "diferencia_consumo": round(cw["valor"] - ca["valor"], 2),
                "efectivo_esperado": ventas_total}

    @router.post("/venta")
    def venta(datos: MovimientoRequest, admin: dict = Depends(verificar_encargado)):
        total, stock = registrar(datos, "VENTA", admin)
        resto = ", ".join(f"{n}: {c}" for n, c in stock.items())
        return {"status": "success", "total": total, "stock_nuevo": stock,
                "message": f"Venta registrada por ${total:.2f}. Stock actual: {resto}."}

    @router.post("/consumo-propio")
    def consumo(datos: MovimientoRequest, admin: dict = Depends(verificar_encargado)):
        total, stock = registrar(datos, "CONSUMO_PROPIO", admin)
        resto = ", ".join(f"{n}: {c}" for n, c in stock.items())
        return {"status": "success", "total": total, "stock_nuevo": stock,
                "message": f"Consumo propio registrado (valor ${total:.2f}). Stock actual: {resto}."}

    @router.get("/resumen")
    def resumen(admin: dict = Depends(verificar_encargado)):
        tickets = pendientes(admin.get("correo"))
        r = resumir(tickets)
        r["movimientos"] = [
            {"fecha": t.get("fecha"), "tipo": t.get("tipo"), "producto": t.get("nombre_producto"),
             "cantidad": t.get("cantidad"), "importe": round(num(t.get("total")) or num(t.get("costo_real")), 2),
             "origen": t.get("origen") or "app", "usuario": t.get("vendedor_correo")}
            for t in sorted(tickets, key=lambda t: str(t.get("fecha")), reverse=True)[:50]]
        return r

    @router.post("/corte")
    def corte(datos: CorteRequest, admin: dict = Depends(verificar_encargado)):
        tickets = pendientes(admin.get("correo"))
        if not tickets:
            raise HTTPException(400, "No hay movimientos pendientes para cortar.")
        r = resumir(tickets)
        dif = round(datos.monto_efectivo_declarado - r["efectivo_esperado"], 2)
        doc = {
            "usuario_nombre": admin.get("nombre"), "usuario_correo": admin.get("correo"),
            "usuario_rol": "Encargado", "origen": "web",
            "total_calculado": r["efectivo_esperado"],
            "monto_efectivo_declarado": datos.monto_efectivo_declarado, "diferencia": dif,
            "consumo_web_valor": r["consumo_web"]["valor"], "consumo_app_valor": r["consumo_app"]["valor"],
            "diferencia_consumo": r["diferencia_consumo"],
            "observaciones": (f"Corte del encargado. Consumo propio: web ${r['consumo_web']['valor']:.2f}, "
                              f"app ${r['consumo_app']['valor']:.2f}, diferencia ${r['diferencia_consumo']:.2f}."),
            "fecha_corte": ahora(),
        }
        corte_id = str(cortes_col.insert_one(doc).inserted_id)
        tickets_col.update_many({"_id": {"$in": [t["_id"] for t in tickets]}},
                                {"$set": {"corte_encargado_id": corte_id, "procesado_en_corte": True}})
        return {"status": "success", "diferencia_efectivo": dif, **r,
                "efectivo_declarado": datos.monto_efectivo_declarado,
                "message": f"Corte guardado. Diferencia de efectivo: ${dif:.2f}."}

    return router