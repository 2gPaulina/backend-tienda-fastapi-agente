import os, psycopg2
from pymongo import MongoClient

mongo = MongoClient(os.environ["MONGO_URI"])["puntoventaGCP"]
pg = psycopg2.connect(os.environ["DATABASE_URL"])
cur = pg.cursor()

def id_de(tabla, nombre):
    cur.execute(f"INSERT INTO {tabla}(nombre) VALUES (%s) "
                f"ON CONFLICT (nombre) DO NOTHING", (nombre,))
    cur.execute(f"SELECT id FROM {tabla} WHERE nombre=%s", (nombre,))
    return cur.fetchone()[0]

vistos = set()
omitidos = []
try:
    for p in mongo.productos.find():
        nombre = (p.get("nombre") or "").strip()
        if not nombre or nombre.lower() in vistos:
            omitidos.append((p.get("id"), nombre))
            continue
        vistos.add(nombre.lower())

        cat = id_de("categorias", p.get("categoria_nombre") or "Sin categoría")
        mar = id_de("marcas", p.get("marca_nombre") or "Sin marca")

        cur.execute("""
            INSERT INTO productos
              (id, nombre, descripcion, precio_compra, precio_venta,
               stock, categoria_id, marca_id, activo)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (id) DO NOTHING""",
            (str(p["id"]), nombre, p.get("descripcion"),
             p.get("precio_compra") or 0,
             max(float(p.get("precio_venta") or 0), 0.01),
             max(int(p.get("inventario") or 0), 0),
             cat, mar, p.get("activo", True)))

        prov = p.get("proveedor")
        nombre_prov = prov.get("nombre") if isinstance(prov, dict) else prov
        if nombre_prov:
            pid = id_de("proveedores", nombre_prov)
            cur.execute("""INSERT INTO producto_proveedor VALUES (%s,%s)
                           ON CONFLICT DO NOTHING""", (str(p["id"]), pid))

    pg.commit()
    cur.execute("SELECT COUNT(*) FROM productos")
    print("Productos cargados:", cur.fetchone()[0])
    print("Omitidos (duplicados o sin nombre):", omitidos)
except Exception:
    pg.rollback()
    raise
