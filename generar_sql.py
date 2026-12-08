import urllib.request
import json

# Reemplaza con la URL real de tu servicio en Render
BASE_URL = "https://backend-tienda-fastapi-agente.onrender.com"

def obtener_json(ruta):
    req = urllib.request.urlopen(f"{BASE_URL}{ruta}")
    return json.loads(req.read().decode("utf-8"))

productos = obtener_json("/productos")
try:
    categorias_mongo = obtener_json("/categorias")
except Exception:
    categorias_mongo = []

try:
    marcas_mongo = obtener_json("/marcas")
except Exception:
    marcas_mongo = []

try:
    proveedores_mongo = obtener_json("/proveedores")
except Exception:
    proveedores_mongo = []

categorias_set = {str(c.get("nombre")).strip(): str(c.get("descripcion") or "").strip() for c in categorias_mongo if c.get("nombre")}
for p in productos:
    cat = str(p.get("categoria_nombre") or "General").strip()
    categorias_set.setdefault(cat, "")

marcas_dict = {}
for m in marcas_mongo:
    if m.get("nombre"):
        marcas_dict[str(m.get("nombre")).strip()] = {
            "empresa": str(m.get("empresa_fabricante") or "").strip(),
            "origen": str(m.get("origen") or "").strip(),
            "distribuidor": str(m.get("distribuidor") or "").strip(),
        }
for p in productos:
    mar = str(p.get("marca_nombre") or "Genérica").strip()
    marcas_dict.setdefault(mar, {"empresa": "", "origen": "", "distribuidor": ""})

proveedores_set = {str(pr.get("nombre")).strip(): str(pr.get("direccion") or "").strip() for pr in proveedores_mongo if pr.get("nombre")}
for p in productos:
    prov = p.get("proveedor")
    if isinstance(prov, dict) and prov.get("nombre"):
        proveedores_set.setdefault(str(prov["nombre"]).strip(), str(prov.get("direccion") or "").strip())
    elif isinstance(prov, str) and prov.strip():
        proveedores_set.setdefault(prov.strip(), "")

ids_vistos = set()
nombres_vistos = set()

with open("carga_completa_mongo_a_supabase.sql", "w", encoding="utf-8") as f:
    for nombre, desc in sorted(categorias_set.items()):
        n_esc = nombre[:80].replace("'", "''")
        d_esc = desc.replace("'", "''")
        f.write(f"INSERT INTO categorias (nombre, descripcion) VALUES ('{n_esc}', '{d_esc}') ON CONFLICT (nombre) DO NOTHING;\n")
    f.write("\n")

    for nombre, info in sorted(marcas_dict.items()):
        n_esc = nombre[:80].replace("'", "''")
        emp = info["empresa"][:120].replace("'", "''")
        ori = info["origen"][:80].replace("'", "''")
        dis = info["distribuidor"][:120].replace("'", "''")
        f.write(
            f"INSERT INTO marcas (nombre, empresa_fabricante, origen, distribuidor) "
            f"VALUES ('{n_esc}', '{emp}', '{ori}', '{dis}') ON CONFLICT (nombre) DO NOTHING;\n"
        )
    f.write("\n")

    for nombre, direccion in sorted(proveedores_set.items()):
        n_esc = nombre[:120].replace("'", "''")
        dir_esc = direccion[:200].replace("'", "''")
        f.write(f"INSERT INTO proveedores (nombre, direccion) VALUES ('{n_esc}', '{dir_esc}') ON CONFLICT (nombre) DO NOTHING;\n")
    f.write("\n")

    for i, p in enumerate(productos, start=1):
        pid_raw = str(p.get("id") or f"750100000{i:04d}").strip()[:13]
        if pid_raw in ids_vistos or not pid_raw:
            pid_raw = f"750999{i:07d}"[:13]
        ids_vistos.add(pid_raw)
        pid = pid_raw.replace("'", "''")

        nom_base = str(p.get("nombre") or f"Producto {i}").strip()
        if nom_base.lower() in nombres_vistos:
            nom_base = f"{nom_base} ({pid})"
        nombres_vistos.add(nom_base.lower())
        nom = nom_base[:150].replace("'", "''")

        desc = str(p.get("descripcion") or "").replace("'", "''")
        pc = max(float(p.get("precio_compra") or 0), 0)
        pv = max(float(p.get("precio_venta") or 1), 0.01)
        stock = max(int(p.get("inventario") or 0), 0)
        es_estrella = "TRUE" if p.get("es_estrella") else "FALSE"
        activo = "FALSE" if p.get("activo") is False else "TRUE"

        cat = str(p.get("categoria_nombre") or "General").strip()[:80].replace("'", "''")
        mar = str(p.get("marca_nombre") or "Genérica").strip()[:80].replace("'", "''")

        f.write(
            f"INSERT INTO productos (id, nombre, descripcion, precio_compra, precio_venta, stock, categoria_id, marca_id, es_estrella, activo) "
            f"VALUES ('{pid}', '{nom}', '{desc}', {pc}, {pv}, {stock}, "
            f"(SELECT id FROM categorias WHERE nombre = '{cat}' LIMIT 1), "
            f"(SELECT id FROM marcas WHERE nombre = '{mar}' LIMIT 1), {es_estrella}, {activo}) "
            f"ON CONFLICT DO NOTHING;\n"
        )

        prov = p.get("proveedor")
        prov_nombre = prov.get("nombre") if isinstance(prov, dict) else (prov if isinstance(prov, str) else None)
        if prov_nombre and str(prov_nombre).strip():
            pr_esc = str(prov_nombre).strip()[:120].replace("'", "''")
            f.write(
                f"INSERT INTO producto_proveedor (producto_id, proveedor_id) "
                f"SELECT pr.id, pv.id FROM productos pr, proveedores pv "
                f"WHERE pr.id = '{pid}' AND pv.nombre = '{pr_esc}' "
                f"ON CONFLICT DO NOTHING;\n"
            )

print(f"SQL generado sin conflictos: {len(ids_vistos)} productos.")