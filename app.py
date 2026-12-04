"""La tiendita de Doña Lupe: aplicación web sencilla (Flask + SQLite)."""
import csv
import io
import os
import secrets
import sqlite3
from datetime import datetime
from functools import wraps
from zoneinfo import ZoneInfo

from flask import (Flask, Response, abort, flash, g, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

BASE = os.path.dirname(os.path.abspath(__file__))
TZ = ZoneInfo("America/Mexico_City")

app = Flask(__name__)
app.config["DATABASE"] = os.path.join(BASE, "instance", "tiendita.db")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"


# ---------------------------------------------------------------- utilidades
def ahora():
    return datetime.now(TZ).strftime("%Y-%m-%d %H:%M:%S")


def hoy():
    return datetime.now(TZ).strftime("%Y-%m-%d")


def numero(valor, minimo=0, entero=False, maximo=1_000_000):
    """Convierte texto a número validado. Devuelve None si no es válido."""
    try:
        n = float(str(valor).strip().replace(",", "."))
    except ValueError:
        return None
    if n != n or n < minimo or n > maximo:      # n != n detecta NaN
        return None
    if entero:
        return int(n) if n == int(n) else None
    return round(n, 2)


def texto(valor, largo=80):
    """Limpia un texto del usuario; devuelve '' si queda vacío o muy largo."""
    t = " ".join(str(valor or "").split())
    return t if len(t) <= largo else ""


def fecha_valida(valor):
    try:
        datetime.strptime(valor, "%Y-%m-%d")
        return True
    except (TypeError, ValueError):
        return False


@app.template_filter("dinero")
def dinero(valor):
    return "${:,.2f}".format(valor or 0)


# ------------------------------------------------------------- base de datos
def get_db():
    if "db" not in g:
        ruta = app.config["DATABASE"]
        os.makedirs(os.path.dirname(ruta), exist_ok=True)
        g.db = sqlite3.connect(ruta)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def cerrar_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db(usuario="lupe", password="lupe1234"):
    """Crea las tablas y el usuario de la dueña si no existen."""
    with app.app_context():
        db = get_db()
        with open(os.path.join(BASE, "schema.sql"), encoding="utf-8") as f:
            db.executescript(f.read())
        if not db.execute("SELECT 1 FROM usuarios LIMIT 1").fetchone():
            db.execute("INSERT INTO usuarios (usuario, password_hash) VALUES (?, ?)",
                       (usuario, generate_password_hash(password)))
        db.commit()


def umbral_bajo():
    fila = get_db().execute("SELECT valor FROM config WHERE clave='umbral'").fetchone()
    return int(fila["valor"]) if fila else 5


# ---------------------------------------------------------------- seguridad
def clave_secreta():
    if os.environ.get("SECRET_KEY"):
        return os.environ["SECRET_KEY"]
    ruta = os.path.join(os.path.dirname(app.config["DATABASE"]), "secret_key")
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    if not os.path.exists(ruta):
        with open(ruta, "w") as f:
            f.write(secrets.token_hex(32))
    with open(ruta) as f:
        return f.read().strip()


@app.before_request
def proteger():
    if not app.secret_key:
        app.secret_key = clave_secreta()
    # 1) Todas las páginas (menos login y archivos estáticos) piden sesión
    if request.endpoint not in ("login", "static") and "usuario_id" not in session:
        return redirect(url_for("login"))
    # 2) Todo POST debe traer el token CSRF
    if request.method == "POST":
        enviado = request.form.get("csrf_token", "")
        if not enviado or not secrets.compare_digest(enviado, session.get("csrf", "")):
            abort(400, "Formulario inválido o vencido. Regresa e inténtalo de nuevo.")


@app.context_processor
def contexto():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return {"csrf_token": session["csrf"], "hoy": hoy()}


@app.after_request
def cabeceras(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Cache-Control"] = "no-store"
    return resp


# -------------------------------------------------------------------- login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        usuario = texto(request.form.get("usuario"), 40)
        fila = get_db().execute("SELECT * FROM usuarios WHERE usuario = ?", (usuario,)).fetchone()
        if fila and check_password_hash(fila["password_hash"], request.form.get("password", "")):
            session.clear()
            session["usuario_id"] = fila["id"]
            session["csrf"] = secrets.token_hex(16)
            return redirect(url_for("inicio"))
        flash("Usuario o contraseña incorrectos.", "error")
    return render_template("login.html")


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


# ---------------------------------------------------------------- productos
def leer_producto_form():
    """Valida el formulario de producto. Devuelve (datos, error)."""
    nombre = texto(request.form.get("nombre"), 60)
    precio = numero(request.form.get("precio"))
    existencia = numero(request.form.get("existencia"), entero=True)
    if not nombre:
        return None, "Escribe el nombre del producto (máximo 60 letras)."
    if precio is None:
        return None, "El precio debe ser un número mayor o igual a 0."
    if existencia is None:
        return None, "La cantidad debe ser un número entero mayor o igual a 0."
    return (nombre, precio, existencia), None


def obtener_producto(pid):
    p = get_db().execute("SELECT * FROM productos WHERE id=? AND activo=1", (pid,)).fetchone()
    if p is None:
        abort(404)
    return p


@app.route("/productos")
def productos():
    q = texto(request.args.get("q"), 60)
    filas = get_db().execute(
        "SELECT * FROM productos WHERE activo=1 AND nombre LIKE ? ESCAPE '\\' ORDER BY nombre",
        ("%" + q.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%",)).fetchall()
    return render_template("productos.html", productos=filas, q=q, umbral=umbral_bajo())


@app.route("/productos/nuevo", methods=["GET", "POST"])
def producto_nuevo():
    if request.method == "POST":
        datos, error = leer_producto_form()
        if error:
            flash(error, "error")
        else:
            db = get_db()
            db.execute("INSERT INTO productos (nombre, precio, existencia) VALUES (?,?,?)", datos)
            db.commit()
            flash("Producto agregado.", "ok")
            return redirect(url_for("productos"))
    return render_template("producto_form.html", p=request.form, titulo="Nuevo producto")


@app.route("/productos/<int:pid>/editar", methods=["GET", "POST"])
def producto_editar(pid):
    p = obtener_producto(pid)
    if request.method == "POST":
        datos, error = leer_producto_form()
        if error:
            flash(error, "error")
            p = request.form
        else:
            db = get_db()
            db.execute("UPDATE productos SET nombre=?, precio=?, existencia=? WHERE id=?",
                       datos + (pid,))
            db.commit()
            flash("Producto actualizado.", "ok")
            return redirect(url_for("productos"))
    return render_template("producto_form.html", p=p, titulo="Editar producto")


@app.post("/productos/<int:pid>/eliminar")
def producto_eliminar(pid):
    obtener_producto(pid)
    db = get_db()
    db.execute("UPDATE productos SET activo=0 WHERE id=?", (pid,))   # se conserva el historial
    db.commit()
    flash("Producto eliminado.", "ok")
    return redirect(url_for("productos"))


# ------------------------------------------------------------------- ventas
def leer_items_venta(db):
    """Lee y valida las líneas del formulario de venta.
    Devuelve (lista de (producto, cantidad), error)."""
    ids = request.form.getlist("producto_id")
    cants = request.form.getlist("cantidad")
    juntos = {}                                   # si repiten un producto, se suman
    for pid_txt, cant_txt in zip(ids, cants):
        if not pid_txt:
            continue
        pid = numero(pid_txt, minimo=1, entero=True)
        cant = numero(cant_txt, minimo=1, entero=True, maximo=10_000)
        if pid is None or cant is None:
            return None, "Revisa las cantidades: deben ser números enteros mayores a 0."
        juntos[pid] = juntos.get(pid, 0) + cant
    if not juntos:
        return None, "Agrega al menos un producto a la venta."
    items = []
    for pid, cant in juntos.items():
        p = db.execute("SELECT * FROM productos WHERE id=? AND activo=1", (pid,)).fetchone()
        if p is None:
            return None, "Uno de los productos ya no existe."
        if cant > p["existencia"]:
            return None, f"No alcanza {p['nombre']}: quedan {p['existencia']}."
        items.append((p, cant))
    return items, None


@app.route("/ventas")
def ventas():
    filas = get_db().execute(
        """SELECT v.*, c.nombre AS cliente FROM ventas v
           LEFT JOIN clientes c ON c.id = v.cliente_id
           ORDER BY v.id DESC LIMIT 50""").fetchall()
    return render_template("ventas.html", ventas=filas)


@app.route("/ventas/nueva", methods=["GET", "POST"])
def venta_nueva():
    db = get_db()
    if request.method == "POST":
        try:
            db.execute("BEGIN IMMEDIATE")           # evita vender dos veces la misma existencia
            items, error = leer_items_venta(db)
            cliente_id = None
            if not error and request.form.get("cliente_id"):
                cliente_id = numero(request.form["cliente_id"], minimo=1, entero=True)
                if cliente_id is None or not db.execute(
                        "SELECT 1 FROM clientes WHERE id=?", (cliente_id,)).fetchone():
                    error = "El cliente elegido no existe."
            if error:
                db.rollback()
                flash(error, "error")
            else:
                total = round(sum(p["precio"] * c for p, c in items), 2)
                cur = db.execute("INSERT INTO ventas (fecha, total, cliente_id) VALUES (?,?,?)",
                                 (ahora(), total, cliente_id))
                venta_id = cur.lastrowid
                for p, c in items:
                    db.execute("""INSERT INTO venta_items (venta_id, producto_id, cantidad, precio_unitario)
                                  VALUES (?,?,?,?)""", (venta_id, p["id"], c, p["precio"]))
                    db.execute("UPDATE productos SET existencia = existencia - ? WHERE id=?",
                               (c, p["id"]))
                if cliente_id:                        # venta fiada: queda como deuda
                    db.execute("""INSERT INTO movimientos_fiado
                                  (cliente_id, tipo, monto, concepto, fecha, venta_id)
                                  VALUES (?, 'cargo', ?, ?, ?, ?)""",
                               (cliente_id, total, f"Venta #{venta_id}", ahora(), venta_id))
                db.commit()
                flash(f"Venta #{venta_id} registrada por {dinero(total)}.", "ok")
                return redirect(url_for("venta_detalle", vid=venta_id))
        except sqlite3.Error:
            db.rollback()
            flash("No se pudo guardar la venta. Inténtalo otra vez.", "error")
    lista = db.execute("SELECT * FROM productos WHERE activo=1 AND existencia>0 ORDER BY nombre").fetchall()
    clientes = db.execute("SELECT * FROM clientes ORDER BY nombre").fetchall()
    return render_template("venta_form.html", productos=lista, clientes=clientes)


@app.route("/ventas/<int:vid>")
def venta_detalle(vid):
    db = get_db()
    v = db.execute("""SELECT v.*, c.nombre AS cliente FROM ventas v
                      LEFT JOIN clientes c ON c.id=v.cliente_id WHERE v.id=?""", (vid,)).fetchone()
    if v is None:
        abort(404)
    items = db.execute("""SELECT i.*, p.nombre FROM venta_items i
                          JOIN productos p ON p.id=i.producto_id WHERE i.venta_id=?""", (vid,)).fetchall()
    return render_template("venta_detalle.html", v=v, items=items)


@app.route("/")
def inicio():
    return redirect(url_for("productos"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
