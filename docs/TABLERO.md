# Tablero de organización (Kanban en texto)

Proyecto individual: una sola persona con todos los roles. Cada tarea vive en una rama de Git.

| Tarea | Día | Responsable | Rama | Estado |
|---|---|---|---|---|
| Entender el caso y definir alcance | 1 | Yo | main | ✅ Hecho |
| Bocetos de pantallas | 1 | Yo | docs/documentacion | ✅ Hecho |
| Diagrama de la base de datos y `schema.sql` | 1 | Yo | main | ✅ Hecho |
| Login con contraseña cifrada y CSRF | 2 | Yo | feature/login-productos | ✅ Hecho |
| Productos: crear, editar, borrar, listar, buscar | 2 | Yo | feature/login-productos | ✅ Hecho |
| Ventas con descuento de inventario | 3 | Yo | feature/ventas | ✅ Hecho |
| Imprevisto: proveedores (reducido) + nota de decisión | 3 | Yo | feature/fiado-alertas-resumen | ✅ Hecho |
| Fiado: clientes, deuda, abonos | 4 | Yo | feature/fiado-alertas-resumen | ✅ Hecho |
| Alerta de bajo inventario | 4 | Yo | feature/fiado-alertas-resumen | ✅ Hecho |
| Resumen del día + CSV + PDF | 4 | Yo | feature/fiado-alertas-resumen | ✅ Hecho |
| Modo oscuro y letra grande | 4 | Yo | feature/login-productos | ✅ Hecho |
| 25 pruebas automáticas | 5 | Yo | feature/pruebas | ✅ Hecho |
| Correcciones tras probar en celular | 5 | Yo | fix/movil-y-clave | ✅ Hecho |
| README, pruebas, cierre | 5 | Yo | docs/documentacion | ✅ Hecho |
| Demo de 8 minutos | 5 | Yo | — | ⏳ Pendiente (guion abajo) |

## Guion de demo (8 min)
1. (1 min) El problema de Doña Lupe y la solución.
2. (1 min) Login → Resumen.
3. (1 min) Productos: agregar uno, buscar, editar.
4. (2 min) Vender 2 productos y mostrar que baja el inventario; intentar vender de más (error).
5. (1.5 min) Fiar a un cliente, registrar abono, intentar abonar de más.
6. (0.5 min) Alerta de bajo inventario.
7. (0.5 min) Proveedores y la decisión del día 3.
8. (0.5 min) Pruebas: `pytest` y cierre.
