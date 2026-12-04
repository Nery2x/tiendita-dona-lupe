"""Pruebas automáticas de la tiendita de Doña Lupe. Ejecutar con:  python -m pytest -v"""
import os
import sys

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import app as tienda  # noqa: E402


@pytest.fixture()
def cliente(tmp_path):
    tienda.app.config.update(DATABASE=str(tmp_path / "prueba.db"), TESTING=True)
    tienda.app.secret_key = "clave-de-prueba"
    tienda.init_db("lupe", "secreta123")
    with tienda.app.test_client() as c:
        yield c


def token(c):
    c.get("/login")
    with c.session_transaction() as s:
        return s["csrf"]


def entrar(c):
    t = token(c)
    c.post("/login", data={"usuario": "lupe", "password": "secreta123", "csrf_token": t})
    return token(c)


def post(c, url, t, **datos):
    datos["csrf_token"] = t
    return c.post(url, data=datos, follow_redirects=True)


def consulta(sql, *args):
    with tienda.app.app_context():
        return tienda.get_db().execute(sql, args).fetchall()


def crear_producto(c, t, nombre="Leche", precio="25", existencia="10"):
    return post(c, "/productos/nuevo", t, nombre=nombre, precio=precio, existencia=existencia)


# P1 -------------------------------------------------------------- seguridad
def test_paginas_piden_login(cliente):
    for url in ["/productos", "/ventas/nueva", "/fiado", "/resumen", "/alertas", "/proveedores"]:
        r = cliente.get(url)
        assert r.status_code == 302 and "/login" in r.location


def test_login_correcto_e_incorrecto(cliente):
    t = token(cliente)
    r = cliente.post("/login", data={"usuario": "lupe", "password": "mal", "csrf_token": t})
    assert "incorrectos" in r.get_data(as_text=True)
    r = cliente.post("/login", data={"usuario": "lupe", "password": "secreta123", "csrf_token": t})
    assert r.status_code == 302
    assert cliente.get("/productos").status_code == 200


def test_contrasena_se_guarda_cifrada(cliente):
    h = consulta("SELECT password_hash FROM usuarios")[0][0]
    assert "secreta123" not in h and h.startswith(("scrypt", "pbkdf2"))


def test_post_sin_csrf_es_rechazado(cliente):
    entrar(cliente)
    r = cliente.post("/productos/nuevo", data={"nombre": "X", "precio": "1", "existencia": "1"})
    assert r.status_code == 400
    assert consulta("SELECT COUNT(*) FROM productos")[0][0] == 0


# P2 ------------------------------------------------------------- productos
def test_crud_productos(cliente):
    t = entrar(cliente)
    assert "Producto agregado" in crear_producto(cliente, t).get_data(as_text=True)
    pid = consulta("SELECT id FROM productos")[0][0]
    post(cliente, f"/productos/{pid}/editar", t, nombre="Leche entera", precio="27.5", existencia="8")
    fila = consulta("SELECT nombre, precio, existencia FROM productos")[0]
    assert tuple(fila) == ("Leche entera", 27.5, 8)
    assert "Leche entera" in cliente.get("/productos").get_data(as_text=True)
    post(cliente, f"/productos/{pid}/eliminar", t)
    assert "Leche entera" not in cliente.get("/productos").get_data(as_text=True)


@pytest.mark.parametrize("nombre,precio,existencia", [
    ("", "10", "1"), ("Pan", "abc", "1"), ("Pan", "-5", "1"), ("Pan", "10", "-2"), ("Pan", "10", "1.5"),
    ("Pan", "nan", "1"), ("Pan", "10", ""), ("x" * 200, "10", "1"),
])
def test_producto_rechaza_datos_invalidos(cliente, nombre, precio, existencia):
    t = entrar(cliente)
    crear_producto(cliente, t, nombre, precio, existencia)
    assert consulta("SELECT COUNT(*) FROM productos")[0][0] == 0


def test_buscar_producto_y_no_inyecta_sql(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "Leche")
    crear_producto(cliente, t, "Pan")
    html = cliente.get("/productos?q=lec").get_data(as_text=True)
    assert "Leche" in html and ">Pan<" not in html
    assert cliente.get("/productos?q=' OR 1=1 --").status_code == 200
    assert consulta("SELECT COUNT(*) FROM productos")[0][0] == 2


def test_texto_html_se_escapa(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "<script>alert(1)</script>")
    assert "<script>alert(1)</script>" not in cliente.get("/productos").get_data(as_text=True)


# P3 --------------------------------------------------------------- ventas
def test_venta_descuenta_inventario(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "Leche", "25", "10")
    crear_producto(cliente, t, "Pan", "3.5", "20")
    r = post(cliente, "/ventas/nueva", t, producto_id=["1", "2"], cantidad=["2", "4"], cliente_id="")
    assert "Venta #1 registrada por $64.00" in r.get_data(as_text=True)
    assert [x[0] for x in consulta("SELECT existencia FROM productos ORDER BY id")] == [8, 16]
    assert consulta("SELECT total FROM ventas")[0][0] == 64.0


def test_venta_no_permite_vender_mas_de_lo_que_hay(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "Leche", "25", "3")
    r = post(cliente, "/ventas/nueva", t, producto_id=["1"], cantidad=["5"], cliente_id="")
    assert "No alcanza Leche" in r.get_data(as_text=True)
    assert consulta("SELECT existencia FROM productos")[0][0] == 3
    assert consulta("SELECT COUNT(*) FROM ventas")[0][0] == 0


def test_venta_con_producto_repetido_suma_cantidades(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "Leche", "25", "5")
    r = post(cliente, "/ventas/nueva", t, producto_id=["1", "1"], cantidad=["3", "3"], cliente_id="")
    assert "No alcanza" in r.get_data(as_text=True)   # 3 + 3 > 5


def test_venta_vacia_o_con_cantidad_invalida(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t)
    assert "al menos un producto" in post(cliente, "/ventas/nueva", t, producto_id=[""], cantidad=["1"]).get_data(as_text=True)
    assert "enteros" in post(cliente, "/ventas/nueva", t, producto_id=["1"], cantidad=["-1"]).get_data(as_text=True)
    assert consulta("SELECT COUNT(*) FROM ventas")[0][0] == 0


# P4 ---------------------------------------------------------------- fiado
def test_fiado_deuda_y_abonos(cliente):
    t = entrar(cliente)
    post(cliente, "/fiado/nuevo", t, nombre="Don Pepe", telefono="722 123 4567")
    post(cliente, "/fiado/1/movimiento", t, tipo="cargo", monto="100", concepto="despensa")
    post(cliente, "/fiado/1/movimiento", t, tipo="abono", monto="40")
    assert "$60.00" in cliente.get("/fiado/1").get_data(as_text=True)


def test_abono_no_puede_superar_la_deuda(cliente):
    t = entrar(cliente)
    post(cliente, "/fiado/nuevo", t, nombre="Don Pepe")
    post(cliente, "/fiado/1/movimiento", t, tipo="cargo", monto="50")
    r = post(cliente, "/fiado/1/movimiento", t, tipo="abono", monto="80")
    assert "no puede ser mayor" in r.get_data(as_text=True)
    assert consulta("SELECT COUNT(*) FROM movimientos_fiado WHERE tipo='abono'")[0][0] == 0


def test_venta_fiada_genera_deuda(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "Leche", "25", "10")
    post(cliente, "/fiado/nuevo", t, nombre="Ana")
    post(cliente, "/ventas/nueva", t, producto_id=["1"], cantidad=["2"], cliente_id="1")
    assert "$50.00" in cliente.get("/fiado/1").get_data(as_text=True)


# P5 ------------------------------------------------- alertas y resumen
def test_alerta_bajo_inventario_y_umbral(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "Sal", "10", "2")
    crear_producto(cliente, t, "Arroz", "20", "50")
    html = cliente.get("/alertas").get_data(as_text=True)
    assert "Sal" in html and "Arroz" not in html
    post(cliente, "/alertas", t, umbral="100")
    assert "Arroz" in cliente.get("/alertas").get_data(as_text=True)
    assert "mayor a 0" in post(cliente, "/alertas", t, umbral="0").get_data(as_text=True)


def test_resumen_del_dia_y_csv(cliente):
    t = entrar(cliente)
    crear_producto(cliente, t, "Leche", "25", "10")
    crear_producto(cliente, t, "Pan", "3", "50")
    post(cliente, "/ventas/nueva", t, producto_id=["1", "2"], cantidad=["2", "10"])
    post(cliente, "/ventas/nueva", t, producto_id=["2"], cantidad=["5"])
    html = cliente.get("/resumen").get_data(as_text=True)
    assert "$95.00" in html                       # 50 + 30 + 15
    csv_ = cliente.get("/resumen.csv").get_data(as_text=True)
    assert "Total vendido,95.0" in csv_ and "Pan,15" in csv_
    assert csv_.index("Pan") < csv_.index("Leche")  # Pan se vendió más piezas
    assert cliente.get("/resumen?fecha=basura").status_code == 200


# P6 ---------------------------------------------------------- proveedores
def test_proveedores_validacion_y_pagado(cliente):
    t = entrar(cliente)
    assert "Revisa los datos" in post(cliente, "/proveedores", t, nombre="Bimbo", monto="100", fecha_pago="mañana").get_data(as_text=True)
    post(cliente, "/proveedores", t, nombre="Bimbo", monto="350", fecha_pago="2030-01-15")
    assert "Bimbo" in cliente.get("/proveedores").get_data(as_text=True)
    post(cliente, "/proveedores/1/pagado", t)
    assert consulta("SELECT pagado FROM proveedores")[0][0] == 1
