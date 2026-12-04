# 🛒 La tiendita de Doña Lupe

Aplicación web sencilla que reemplaza la libreta de una abarrotera: productos e inventario, ventas, fiado, alertas de bajo inventario y resumen del día. Funciona en celular y en computadora.

**Tecnología:** Python 3 + Flask, base de datos SQLite (archivo `instance/tiendita.db`), HTML/CSS/JS sin librerías externas.

## Instalación

```bash
git clone <url-del-repositorio> && cd tiendita-dona-lupe
python -m venv .venv
source .venv/bin/activate          # En Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py                     # (opcional) datos de ejemplo para la demo
python app.py                      # abre http://localhost:5000
```

Si no corres `seed.py`, la base se crea vacía al iniciar con el usuario **lupe** / contraseña **lupe1234**.
> ⚠️ Cambia esa contraseña antes de usar el sistema de verdad: `python -c "from app import *; init_db()"` crea el usuario inicial solo si no existe; para cambiarla borra `instance/tiendita.db` e inicia con `init_db('lupe','tu-clave')` o edita el hash con la consola de SQLite.

Para ver la app en tu celular, conéctalo a la misma red Wi-Fi y abre `http://IP-DE-LA-COMPUTADORA:5000`.

## Uso (para Doña Lupe)

| Quiero… | Voy a… |
|---|---|
| Ver cómo va el día | **Resumen** (📊): total vendido, número de ventas, más vendidos, fiado y abonos. Botones **CSV** y **PDF / Imprimir**. |
| Dar de alta o corregir un producto | **Productos** (📦) → *+ Agregar* / *Editar* / *Borrar*. El buscador filtra por nombre. |
| Vender | **Vender** (💵) → elige producto y cantidad, *+ Otro producto* para más, *Registrar venta*. El inventario baja solo. Si el cliente no paga, elige *Fiar a…*. |
| Anotar un fiado o un abono | **Fiado** (📒) → entra al cliente → escribe el monto → *Registrar abono* o *Registrar fiado*. |
| Saber qué se está acabando | El **Resumen** muestra un aviso rojo; ahí o en `/alertas` se cambia a partir de cuántas piezas avisar. |
| Anotar lo que debo a proveedores | **Proveed.** (🚚) → proveedor, monto y fecha límite; marca *Pagado* al liquidar. |
| Leer mejor | Botones **A+** (letra grande) y **🌙** (modo oscuro) arriba. |

## Pruebas

```bash
python -m pytest -v        # 25 pruebas automáticas
```
Detalle en [`docs/PRUEBAS.md`](docs/PRUEBAS.md).

## Estructura

```
app.py            rutas, validaciones y lógica
schema.sql        tablas de la base de datos
seed.py           datos de ejemplo
templates/        pantallas (HTML)
static/           estilos y JavaScript
tests/            pruebas automáticas
docs/             boceto, diagrama de BD, pruebas, nota de decisión, tablero, cierre
```

## Seguridad básica aplicada
- Todas las páginas exigen inicio de sesión; contraseña guardada cifrada (hash).
- Token CSRF en todos los formularios que modifican datos.
- Consultas SQL parametrizadas (sin inyección SQL) y plantillas con escape automático (sin XSS).
- Validación en el servidor de precios, cantidades, fechas y longitudes; las restricciones `CHECK` de la base son una segunda barrera.
- Las ventas usan una transacción: o se guarda todo (venta, renglones, inventario, deuda) o nada.
- "Borrar" un producto lo oculta, para no perder el historial de ventas.

## Límites conocidos / segunda versión
Un solo rol y un solo usuario, sin cambio de contraseña desde la app, sin límite de intentos de login, sin cancelar ventas, y los proveedores solo manejan un pago por registro.
