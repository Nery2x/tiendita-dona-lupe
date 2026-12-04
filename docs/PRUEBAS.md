# Lista de pruebas y resultados

**Entorno:** Python 3.13, Flask 3.1, SQLite. **Resultado automático:** `25 passed` (`python -m pytest -v`, ≈5 s). Cada prueba usa una base de datos temporal nueva.

## Pruebas automáticas (archivo `tests/test_app.py`)

| # | Prueba | Qué comprueba | Resultado |
|---|---|---|---|
| 1 | `test_paginas_piden_login` | 6 páginas protegidas redirigen a `/login` sin sesión | ✅ |
| 2 | `test_login_correcto_e_incorrecto` | Contraseña mala → mensaje; buena → entra | ✅ |
| 3 | `test_contrasena_se_guarda_cifrada` | La BD guarda un hash, no la contraseña | ✅ |
| 4 | `test_post_sin_csrf_es_rechazado` | POST sin token → 400 y no se guarda nada | ✅ |
| 5 | `test_crud_productos` | Crear, editar, listar y eliminar producto | ✅ |
| 6–13 | `test_producto_rechaza_datos_invalidos` (8 casos) | Nombre vacío/largo, precio texto/negativo/NaN, cantidad negativa/decimal/vacía | ✅ ×8 |
| 14 | `test_buscar_producto_y_no_inyecta_sql` | Búsqueda por nombre; `' OR 1=1 --` no rompe nada | ✅ |
| 15 | `test_texto_html_se_escapa` | `<script>` en un nombre se muestra como texto | ✅ |
| 16 | `test_venta_descuenta_inventario` | Venta de 2 productos: total $64 y existencias 10→8, 20→16 | ✅ |
| 17 | `test_venta_no_permite_vender_mas_de_lo_que_hay` | 5 de 3 piezas → error, sin venta ni cambio | ✅ |
| 18 | `test_venta_con_producto_repetido_suma_cantidades` | 3 + 3 sobre existencia 5 → error | ✅ |
| 19 | `test_venta_vacia_o_con_cantidad_invalida` | Venta sin productos o cantidad −1 → error | ✅ |
| 20 | `test_fiado_deuda_y_abonos` | Cargo 100, abono 40 → debe $60 | ✅ |
| 21 | `test_abono_no_puede_superar_la_deuda` | Abono 80 sobre deuda 50 → rechazado | ✅ |
| 22 | `test_venta_fiada_genera_deuda` | Venta de $50 fiada → deuda $50 | ✅ |
| 23 | `test_alerta_bajo_inventario_y_umbral` | Solo aparece el producto bajo; cambiar umbral; umbral 0 rechazado | ✅ |
| 24 | `test_resumen_del_dia_y_csv` | Total $95, ranking por piezas, CSV correcto, fecha basura no truena | ✅ |
| 25 | `test_proveedores_validacion_y_pagado` | Fecha inválida rechazada; marcar pagado | ✅ |

## Pruebas manuales (celular simulado 390×780 px, Chromium)

| # | Acción | Esperado | Resultado |
|---|---|---|---|
| M1 | Entrar con `lupe / lupe1234` | Llega al Resumen | ✅ |
| M2 | Registrar venta con 2 renglones en el formulario | El total se calcula en pantalla y al guardar muestra "Venta #4 registrada por $47.00" | ✅ |
| M3 | Revisar 5 pantallas principales en ancho de celular | Sin scroll horizontal de la página | ✅ |
| M4 | Botón 🌙 y A+ | Cambia a modo oscuro y letra grande; se conserva al recargar | ✅ |
| M5 | Ver Productos en celular | Botones Editar/Borrar visibles (se corrigió un recorte durante la prueba) | ✅ |

## Errores encontrados al probar
1. **La primera petición después de arrancar el servidor daba error 500** (la clave secreta se asignaba demasiado tarde). Corregido: se asigna al cargar la aplicación.
2. **El botón "Borrar" quedaba cortado en celular.** Corregido: los botones se apilan.
