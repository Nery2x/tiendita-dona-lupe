# Nota de decisión — Imprevisto del día 3: proveedores

**Petición de Doña Lupe:** "Ahora también quiero registrar a mis proveedores y saber cuándo les debo pagar."

**Decisión: hacerlo de forma reducida.**

**Qué se hizo.** Una sola pantalla (🚚 Proveedores) donde se anota el proveedor, un concepto opcional, el monto y la fecha límite de pago. La lista se ordena por fecha, marca en rojo lo *Vencido*, en amarillo lo que vence *Hoy* y permite marcar *Pagado*. Es una tabla nueva (`proveedores`) sin relación con las demás, así que no pone en riesgo ventas ni inventario.

**Por qué no completo.** Un módulo completo de proveedores (catálogo, teléfonos, compras que suban el inventario, historial de pagos, pagos parciales) es casi otro proyecto y se comería los días de fiado, alertas y resumen, que son obligatorios y de los que Doña Lupe depende todos los días.

**Por qué no dejarlo para después.** Lo que ella realmente necesita ("saber cuándo debo pagar") se resuelve con muy poco: tres datos y una lista ordenada. Dejarlo fuera dejaría sin respuesta justo la petición, y se logró en cerca de una hora sin tocar el resto del sistema.

**Qué queda para la versión 2:** catálogo de proveedores con teléfono, pagos parciales, historial de pagos, y que una compra a proveedor aumente la existencia del producto.
