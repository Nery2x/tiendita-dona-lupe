"""Carga datos de ejemplo para la demostración:  python seed.py"""
from app import app, init_db, get_db, ahora

init_db()
with app.app_context():
    db = get_db()
    if db.execute("SELECT 1 FROM productos").fetchone():
        raise SystemExit("Ya hay datos; no se cargó nada.")
    for n, p, e in [("Leche 1 L", 26, 24), ("Pan de caja", 42, 3), ("Huevo (pieza)", 3.5, 90),
                    ("Refresco 600 ml", 18, 36), ("Tortillas (kg)", 24, 2), ("Sabritas", 19, 40),
                    ("Frijol 1 kg", 38, 12), ("Jabón de barra", 15, 4)]:
        db.execute("INSERT INTO productos (nombre, precio, existencia) VALUES (?,?,?)", (n, p, e))
    db.execute("INSERT INTO clientes (nombre, telefono) VALUES ('Don Pepe', '722 555 0101'), ('Sra. Carmen', '722 555 0202')")
    db.execute("INSERT INTO proveedores (nombre, concepto, monto, fecha_pago) VALUES ('Distribuidora La Güera', 'Refrescos', 1250, date('now'))")
    for items, cli in [([(1, 3), (3, 12)], None), ([(4, 4), (6, 2)], None), ([(2, 2), (5, 1)], 1)]:
        total = sum(db.execute("SELECT precio FROM productos WHERE id=?", (i,)).fetchone()[0] * c for i, c in items)
        vid = db.execute("INSERT INTO ventas (fecha, total, cliente_id) VALUES (?,?,?)", (ahora(), total, cli)).lastrowid
        for i, c in items:
            pr = db.execute("SELECT precio FROM productos WHERE id=?", (i,)).fetchone()[0]
            db.execute("INSERT INTO venta_items (venta_id, producto_id, cantidad, precio_unitario) VALUES (?,?,?,?)", (vid, i, c, pr))
            db.execute("UPDATE productos SET existencia = existencia - ? WHERE id=?", (c, i))
        if cli:
            db.execute("INSERT INTO movimientos_fiado (cliente_id, tipo, monto, concepto, fecha, venta_id) VALUES (?, 'cargo', ?, ?, ?, ?)",
                       (cli, total, f"Venta #{vid}", ahora(), vid))
    db.execute("INSERT INTO movimientos_fiado (cliente_id, tipo, monto, concepto, fecha) VALUES (2,'cargo',120,'Despensa',?)", (ahora(),))
    db.execute("INSERT INTO movimientos_fiado (cliente_id, tipo, monto, concepto, fecha) VALUES (2,'abono',50,'Abono',?)", (ahora(),))
    db.commit()
print("Datos de ejemplo cargados. Usuario: lupe / Contraseña: lupe1234")
