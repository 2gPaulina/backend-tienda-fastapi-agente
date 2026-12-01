import os
from datetime import datetime
from statistics import mean, pstdev

import httpx
from fastapi import APIRouter

router = APIRouter(prefix="/agente", tags=["Agente"])

API_URL = os.getenv("API_INTERNA_URL", "https://backend-tienda-fastapi-agente.onrender.com")


async def obtener_datos():
    async with httpx.AsyncClient(timeout=60) as client:
        r_prod = await client.get(f"{API_URL}/productos")
        r_cortes = await client.get(f"{API_URL}/caja/cortes")
        r_prod.raise_for_status()
        r_cortes.raise_for_status()
        return r_prod.json(), r_cortes.json()


def analizar_inventario(productos):
    hallazgos = []
    for p in productos:
        nombre = p.get("nombre", "Sin nombre")
        inv = p.get("inventario") or 0

        if inv < 5:
            hallazgos.append({
                "area": "inventario", "severidad": "alta",
                "detalle": f"{nombre}: stock crítico ({inv} un.)",
                "recomendacion": f"Reabastecer pronto, sugerido: {max(20 - inv, 10)} unidades"
            })
        elif inv < 15:
            hallazgos.append({
                "area": "inventario", "severidad": "media",
                "detalle": f"{nombre}: stock bajo ({inv} un.)",
                "recomendacion": "Programar reabastecimiento"
            })

        if p.get("prueba_calidad_aprobada") is False:
            hallazgos.append({
                "area": "inventario", "severidad": "alta",
                "detalle": f"{nombre}: calidad rechazada",
                "recomendacion": "Retirar de venta y revisar lote"
            })

        if not p.get("categoria_nombre") or not p.get("marca_nombre"):
            hallazgos.append({
                "area": "inventario", "severidad": "baja",
                "detalle": f"{nombre}: sin categoría o marca",
                "recomendacion": "Completar datos del producto"
            })
    return hallazgos


def analizar_caja(cortes):
    hallazgos = []
    montos = []
    diferencias_por_empleado = {}

    for c in cortes:
        empleado = c.get("usuario_nombre") or c.get("usuario_correo") or "Desconocido"
        calculado = float(c.get("total_calculado") or 0)
        declarado = float(c.get("monto_efectivo_declarado") or 0)
        montos.append(calculado or declarado)

        diff = declarado - calculado
        if calculado and abs(diff) > 50:  # umbral ajustable
            tipo = "sobrante" if diff > 0 else "faltante"
            diferencias_por_empleado[empleado] = diferencias_por_empleado.get(empleado, 0) + 1
            hallazgos.append({
                "area": "caja",
                "severidad": "alta" if abs(diff) > 200 else "media",
                "detalle": f"{empleado}: {tipo} de ${abs(diff):.2f} ({c.get('fecha_corte', 'N/A')})",
                "recomendacion": "Revisar el arqueo con el empleado"
            })

    # Cortes atípicos (más de 2 desviaciones estándar)
    if len(montos) >= 5:
        prom, desv = mean(montos), pstdev(montos)
        if desv:
            for c in cortes:
                m = float(c.get("total_calculado") or c.get("monto_efectivo_declarado") or 0)
                if abs(m - prom) > 2 * desv:
                    hallazgos.append({
                        "area": "caja", "severidad": "media",
                        "detalle": f"Corte atípico de ${m:.2f} (promedio ${prom:.2f})",
                        "recomendacion": "Verificar ventas de ese turno"
                    })

    # Empleados con diferencias repetidas
    for empleado, n in diferencias_por_empleado.items():
        if n >= 2:
            hallazgos.append({
                "area": "caja", "severidad": "alta",
                "detalle": f"{empleado} tiene {n} cortes con diferencias",
                "recomendacion": "Revisar patrón de este empleado"
            })
    return hallazgos


@router.post("/analizar")
async def analizar():
    productos, cortes = await obtener_datos()
    hallazgos = analizar_inventario(productos) + analizar_caja(cortes)

    orden = {"alta": 0, "media": 1, "baja": 2}
    hallazgos.sort(key=lambda h: orden[h["severidad"]])

    return {
        "ejecutado": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total": len(hallazgos),
        "hallazgos": hallazgos
    }