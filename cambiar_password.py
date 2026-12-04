"""Cambia la contraseña de la dueña:  python cambiar_password.py"""
import getpass
from werkzeug.security import generate_password_hash
from app import app, init_db, get_db

init_db()
nueva = getpass.getpass("Nueva contraseña (mínimo 8 caracteres): ")
if len(nueva) < 8:
    raise SystemExit("Muy corta. No se cambió nada.")
with app.app_context():
    db = get_db()
    db.execute("UPDATE usuarios SET password_hash=?", (generate_password_hash(nueva),))
    db.commit()
print("Contraseña actualizada.")
