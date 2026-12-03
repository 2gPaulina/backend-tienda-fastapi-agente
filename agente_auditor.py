
import os
from datetime import datetime
from statistics import mean, pstdev
import math

import httpx
from fastapi import APIRouter, HTTPException

router = APIRouter(prefix="/agente", tags=["Agente"])

# Se configura desde main.py para guardar cada ejecución en MongoDB.
historial_collection = None

def configurar_historial(collection):
    global historial_collection
    historial_collection = collection

API_URL = os.getenv(
    "API_INTERNA_URL",
    "https://backend-tienda-fastapi-agente.onrender.com"
).rstrip("/")


# Convierte cantidades a números de forma segura
def numero(valor, defecto=None):
    try:
        if valor is None:
            return defecto

        resultado = float(valor)

        if not math.isfinite(resultado):
            return defecto

        return resultado

    except (ValueError, TypeError):
        return defecto

# OBTENER INFORMACIÓN DEL SISTEMA
async def obtener_datos():
    try:
        async with httpx.AsyncClient(timeout=60) as client:
            r_prod = await client.get(f"{API_URL}/productos")
            r_cortes = await client.get(f"{API_URL}/caja/cortes")

            r_prod.raise_for_status()
            r_cortes.raise_for_status()

            productos = r_prod.json()
            cortes = r_cortes.json()

            if not isinstance(productos, list) or not isinstance(cortes, list):
                raise HTTPException(
                    status_code=502,
                    detail="La API devolvió datos con un formato incorrecto."
                )

            return productos, cortes

    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=502,
            detail=f"Error al consultar la API: {e.response.status_code}"
        )

    except httpx.RequestError:
        raise HTTPException(
            status_code=502,
            detail="No fue posible conectar con la API principal."
        )


# --------------------------------------------------
# ANÁLISIS DE INVENTARIO
# --------------------------------------------------
def analizar_inventario(productos):

    hallazgos = []

    for p in productos:

        nombre = p.get("nombre", "Sin nombre")
        inv = numero(p.get("inventario"))

        if inv is None or inv < 0:
            hallazgos.append({
                "area": "inventario",
                "severidad": "media",
                "detalle": f"{nombre}: inventario inválido o incompleto",
                "recomendacion": "Verificar las existencias registradas."
            })
        else:

            if inv <= 1:
                severidad = "alta"
                recomendacion = "Reabastecimiento urgente."

            elif inv <= 5:
                severidad = "media"
                recomendacion = "Programar reabastecimiento."

            elif inv < 15:
                severidad = "baja"
                recomendacion = "Monitorear las existencias."

            else:
                severidad = None

            if severidad:
                hallazgos.append({
                    "area": "inventario",
                    "severidad": severidad,
                    "detalle": f"{nombre}: stock de {inv:g} unidades",
                    "recomendacion": recomendacion
                })

        if p.get("prueba_calidad_aprobada") is False:
            hallazgos.append({
                "area": "inventario",
                "severidad": "alta",
                "detalle": f"{nombre}: calidad rechazada",
                "recomendacion": "Retirar de venta y revisar el lote."
            })

        if not p.get("categoria_nombre") or not p.get("marca_nombre"):
            hallazgos.append({
                "area": "inventario",
                "severidad": "baja",
                "detalle": f"{nombre}: sin categoría o marca",
                "recomendacion": "Completar los datos del producto."
            })

    return hallazgos


# --------------------------------------------------
# ANÁLISIS DE CORTES DE CAJA
# --------------------------------------------------
def analizar_caja(cortes):

    hallazgos = []
    montos = []
    diferencias_por_empleado = {}

    for c in cortes:

        empleado = (
            c.get("usuario_nombre")
            or c.get("usuario_correo")
            or "Desconocido"
        )

        calculado = numero(c.get("total_calculado"))
        declarado = numero(c.get("monto_efectivo_declarado"))

        # Evitar comparar registros incompletos
        if calculado is None or declarado is None:
            hallazgos.append({
                "area": "caja",
                "severidad": "media",
                "detalle": f"{empleado}: corte con información incompleta",
                "recomendacion": "Verificar los montos registrados."
            })
            continue

        diferencia = declarado - calculado

        montos.append(calculado)

        # Detectar faltantes y sobrantes
        if abs(diferencia) > 50:

            tipo = "sobrante" if diferencia > 0 else "faltante"

            diferencias_por_empleado[empleado] = (
                diferencias_por_empleado.get(empleado, 0) + 1
            )

            hallazgos.append({
                "area": "caja",
                "severidad": "alta" if abs(diferencia) > 200 else "media",
                "detalle": (
                    f"{empleado}: {tipo} de "
                    f"${abs(diferencia):.2f}"
                ),
                "recomendacion": "Revisar el arqueo de caja."
            })

    # Detectar cortes atípicos
    if len(montos) >= 5:

        promedio = mean(montos)
        desviacion = pstdev(montos)

        if desviacion > 0:

            for c in cortes:

                monto = numero(c.get("total_calculado"))

                if monto is None:
                    continue

                if abs(monto - promedio) > 2 * desviacion:

                    hallazgos.append({
                        "area": "caja",
                        "severidad": "media",
                        "detalle": (
                            f"Corte atípico de ${monto:.2f}. "
                            f"Promedio: ${promedio:.2f}"
                        ),
                        "recomendacion": "Verificar las ventas del turno."
                    })

    # Detectar diferencias repetidas
    for empleado, cantidad in diferencias_por_empleado.items():

        if cantidad >= 2:

            hallazgos.append({
                "area": "caja",
                "severidad": "alta",
                "detalle": (
                    f"{empleado} tiene {cantidad} "
                    "cortes con diferencias."
                ),
                "recomendacion": "Revisar el historial de cortes."
            })

    return hallazgos


# --------------------------------------------------
# ORDENAR RESULTADOS POR SEVERIDAD
# --------------------------------------------------
def ordenar_hallazgos(hallazgos):
    orden = {
        "alta": 0,
        "media": 1,
        "baja": 2
    }

    return sorted(
        hallazgos,
        key=lambda hallazgo: orden.get(hallazgo.get("severidad"), 3)
    )


# --------------------------------------------------
# ENDPOINT PRINCIPAL DEL AGENTE
# Ejecuta ambos análisis, pero devuelve resultados separados.
# --------------------------------------------------
@router.post("/analizar")
async def analizar():

    productos, cortes = await obtener_datos()

    # Ambos análisis se ejecutan en una sola solicitud.
    hallazgos_inventario = ordenar_hallazgos(
        analizar_inventario(productos)
    )
    hallazgos_caja = ordenar_hallazgos(
        analizar_caja(cortes)
    )

    ejecutado_dt = datetime.utcnow()
    ejecutado = ejecutado_dt.strftime("%Y-%m-%d %H:%M:%S")

    resultado = {
        "ejecutado": ejecutado,
        "total_general": len(hallazgos_inventario) + len(hallazgos_caja),
        "inventario": {
            "total": len(hallazgos_inventario),
            "hallazgos": hallazgos_inventario
        },
        "caja": {
            "total": len(hallazgos_caja),
            "hallazgos": hallazgos_caja
        }
    }

    # Guardar una copia histórica para poder consultar ejecuciones por fecha.
    if historial_collection is not None:
        documento = {
            "ejecutado": ejecutado,
            "fecha_ejecucion": ejecutado_dt,
            "total_general": resultado["total_general"],
            "inventario": resultado["inventario"],
            "caja": resultado["caja"]
        }
        guardado = historial_collection.insert_one(documento)
        resultado["id_ejecucion"] = str(guardado.inserted_id)

    return resultado
