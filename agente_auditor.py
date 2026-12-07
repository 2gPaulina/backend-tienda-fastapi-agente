import os
import time
import math
import asyncio
from datetime import datetime
from statistics import mean, pstdev

import httpx
from fastapi import APIRouter, HTTPException

import agente_ia

router = APIRouter(prefix="/agente", tags=["Agente"])

# Se configura desde main.py para guardar cada ejecución en MongoDB.
historial_collection = None
_ultima_ejecucion = 0.0


def configurar_historial(collection):
    global historial_collection
    historial_collection = collection


API_URL = os.getenv(
    "API_INTERNA_URL",
    "https://backend-tienda-fastapi-agente.onrender.com"
).rstrip("/")


def numero(valor, defecto=None):
    try:
        if valor is None:
            return defecto
        resultado = float(valor)
        return resultado if math.isfinite(resultado) else defecto
    except (ValueError, TypeError):
        return defecto


async def obtener_datos():
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r_prod = await client.get(f"{API_URL}/productos")
            r_cortes = await client.get(f"{API_URL}/caja/cortes")
            r_prod.raise_for_status()
            r_cortes.raise_for_status()
            productos, cortes = r_prod.json(), r_cortes.json()
            if not isinstance(productos, list) or not isinstance(cortes, list):
                raise HTTPException(status_code=502, detail="La API devolvió datos con un formato incorrecto.")
            return productos, cortes
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"Error al consultar la API: {e.response.status_code}")
    except httpx.RequestError:
        raise HTTPException(status_code=502, detail="No fue posible conectar con la API principal.")


# --------------------------------------------------
# REGLAS FIJAS (respaldo cuando la IA no responde)
# --------------------------------------------------
def analizar_inventario(productos):
    hallazgos = []
    for p in productos:
        nombre = p.get("nombre", "Sin nombre")
        inv = numero(p.get("inventario"))

        if inv is None or inv < 0:
            hallazgos.append({"area": "inventario", "severidad": "media",
                              "detalle": f"{nombre}: inventario inválido o incompleto",
                              "recomendacion": "Verificar las existencias registradas."})
        else:
            if inv <= 1:
                severidad, recomendacion = "alta", "Reabastecimiento urgente."
            elif inv <= 5:
                severidad, recomendacion = "media", "Programar reabastecimiento."
            elif inv < 15:
                severidad, recomendacion = "baja", "Monitorear las existencias."
            else:
                severidad = None
            if severidad:
                hallazgos.append({"area": "inventario", "severidad": severidad,
                                  "detalle": f"{nombre}: stock de {inv:g} unidades",
                                  "recomendacion": recomendacion})

        if p.get("prueba_calidad_aprobada") is False:
            hallazgos.append({"area": "inventario", "severidad": "alta",
                              "detalle": f"{nombre}: calidad rechazada",
                              "recomendacion": "Retirar de venta y revisar el lote."})

        if not p.get("categoria_nombre") or not p.get("marca_nombre"):
            hallazgos.append({"area": "inventario", "severidad": "baja",
                              "detalle": f"{nombre}: sin categoría o marca",
                              "recomendacion": "Completar los datos del producto."})
    return hallazgos


def analizar_caja(cortes):
    """El corte de la app es automático y siempre manda $0 contado: solo se comparan los
    cortes conciliados por el Encargado (o hechos en la web); el resto son pendientes."""
    hallazgos, montos, repetidas = [], [], {}

    pendientes = [c for c in cortes
                  if not (c.get("conciliado") or c.get("origen") == "web")
                  and c.get("usuario_rol") != "Encargado"
                  and (numero(c.get("total_calculado"), 0) or 0) > 0]
    if pendientes:
        total = sum(numero(c.get("total_calculado"), 0) for c in pendientes)
        hallazgos.append({"area": "caja", "severidad": "media",
                          "detalle": f"{len(pendientes)} cortes de la app sin conciliar por el Encargado (${total:.2f})",
                          "recomendacion": "Contar el efectivo y conciliarlos en Venta y consumo."})

    for c in cortes:
        if not (c.get("conciliado") or c.get("origen") == "web"):
            continue
        empleado = c.get("usuario_nombre") or c.get("usuario_correo") or "Desconocido"
        calculado = numero(c.get("total_calculado"))
        declarado = numero(c.get("monto_efectivo_declarado"))
        if calculado is None or declarado is None:
            continue
        montos.append(calculado)
        dif = declarado - calculado
        if abs(dif) > 50:
            repetidas[empleado] = repetidas.get(empleado, 0) + 1
            hallazgos.append({"area": "caja", "severidad": "alta" if abs(dif) > 200 else "media",
                              "detalle": f"{empleado}: {'sobrante' if dif > 0 else 'faltante'} de ${abs(dif):.2f} (la app reportó ${calculado:.2f}, se contaron ${declarado:.2f})",
                              "recomendacion": "Revisar el arqueo de caja."})

    if len(montos) >= 5 and pstdev(montos) > 0:
        promedio, desviacion = mean(montos), pstdev(montos)
        for monto in montos:
            if abs(monto - promedio) > 2 * desviacion:
                hallazgos.append({"area": "caja", "severidad": "media",
                                  "detalle": f"Corte atípico de ${monto:.2f}. Promedio: ${promedio:.2f}",
                                  "recomendacion": "Verificar las ventas del turno."})

    for empleado, cantidad in repetidas.items():
        if cantidad >= 2:
            hallazgos.append({"area": "caja", "severidad": "alta",
                              "detalle": f"{empleado} tiene {cantidad} cortes con diferencias.",
                              "recomendacion": "Revisar el historial de cortes."})
    return hallazgos


def ordenar_hallazgos(hallazgos):
    orden = {"alta": 0, "media": 1, "baja": 2}
    return sorted(hallazgos, key=lambda h: orden.get(h.get("severidad"), 3))


# --------------------------------------------------
# ENDPOINT PRINCIPAL DEL AGENTE
# --------------------------------------------------
@router.post("/analizar")
async def analizar():
    global _ultima_ejecucion
    if time.time() - _ultima_ejecucion < 20:
        raise HTTPException(status_code=429, detail="Espera unos segundos antes de volver a ejecutar el agente.")
    _ultima_ejecucion = time.time()

    productos, cortes = await obtener_datos()
    ia = await asyncio.to_thread(
        agente_ia.ejecutar, analizar_inventario(productos), analizar_caja(cortes)
    )
    hallazgos_inventario = ordenar_hallazgos(ia["inventario"])
    hallazgos_caja = ordenar_hallazgos(ia["caja"])

    ejecutado_dt = datetime.utcnow()
    ejecutado = ejecutado_dt.strftime("%Y-%m-%d %H:%M:%S")

    resultado = {
        "ejecutado": ejecutado,
        "modo": ia["modo"],
        "pasos": ia["pasos"],
        "total_general": len(hallazgos_inventario) + len(hallazgos_caja),
        "inventario": {"total": len(hallazgos_inventario), "hallazgos": hallazgos_inventario},
        "caja": {"total": len(hallazgos_caja), "hallazgos": hallazgos_caja},
    }

    if historial_collection is not None:
        guardado = historial_collection.insert_one({
            "ejecutado": ejecutado, "fecha_ejecucion": ejecutado_dt,
            "modo": ia["modo"], "pasos": ia["pasos"],
            "total_general": resultado["total_general"],
            "inventario": resultado["inventario"], "caja": resultado["caja"],
        })
        resultado["id_ejecucion"] = str(guardado.inserted_id)

    return resultado