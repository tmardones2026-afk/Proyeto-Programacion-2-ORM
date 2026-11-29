# Propuesta de presentación (15 min + 5 min de preguntas)

Formato sugerido: 10 diapositivas, una boilerplate al inicio y demo en vivo al final.

Para el paso a paso de la demostración (datos, clics y mensajes esperados), usa `docs/GUIA_DEFENSA.md`.

## Diapositiva 1 — Portada
- Título: **Sistema de Gestión de Restaurante con ORM**.
- Integrantes: Diego Vásquez, Tomás Mardones, Benjamín Arrué y Paula Pastén.
- Fecha y logo del departamento.
- enlace al repositorio GitHub.

## Diapositiva 2 — El problema
- Un restaurante necesita registrar ingredientes, menús, clientes y pedidos sin hojas de cálculo.
- Se requiere control de inventario, recetas, boletas y estadísticas de ventas.
- Objetivo: centralizar la operación en una interfaz gráfica.

## Diapositiva 3 — Diagrama de clases
- Mostrar el PDF `UML.pdf`, generado desde los modelos y los CRUD para que no quede desactualizado.
- Explicar las seis clases y las relaciones:
  - Cliente 1 — N Pedido.
  - Pedido 1 — N DetallePedido.
  - Menu N — M Ingrediente (tabla `MenuIngrediente`).
- Resaltar restricciones: correo de cliente único y nombre de ingrediente único.

## Diapositiva 4 — Arquitectura general
- Capas: modelos ORM → CRUD → servicios (`compra.py`, `boleta.py`, `estadistica_crud.py`) → GUI.
- Beneficios: separación de responsabilidades, código modular y fácil de extender.
- Tecnologías: Python, SQLAlchemy, SQLite, CustomTkinter, Matplotlib.

## Diapositiva 5 — Flujo principal del programa
1. `app.py` crea tablas y abre `gui/app.py`.
2. El menú lateral permite elegir uno de los siete paneles.
3. Cada panel abre una sesión de SQLAlchemy, llama al CRUD correspondiente y cierra la sesión.
4. Los cambios se guardan en `restaurante.db`.

## Diapositiva 6 — CRUD y validaciones
- Clientes, ingredientes, menús y pedidos con Crear/Leer/Actualizar/Eliminar.
- Validaciones humanas: campos vacíos, caracteres inválidos, números negativos y duplicados.
- Mensajes claros con `messagebox` para cada error.

## Diapositiva 7 — Panel de compra y boleta
- Selección de cliente, carrito de menús y total dinámico.
- `confirmar_compra` crea el pedido y sus detalles en una sola transacción.
- `generar_boleta` produce el comprobante y se muestra en `VentanaBoleta`.

## Diapositiva 8 — Pedidos y gráficos
- Historial filtrable por cliente, pedidos ordenables por encabezado y edición de cliente/descripción.
- Gráficos: ventas diarias/semanales/mensuales/anuales, menús más comprados (barras y pastel) e ingredientes más usados.

## Diapositiva 9 — Demostración en vivo (5-6 min)
Rutina sugerida (usar `seed.py` antes):
1. Agregar un ingrediente nuevo y repetirlo para mostrar el rechazo por duplicado.
2. Crear un menú asignando ingredientes y cantidades.
3. Registrar un cliente con correo duplicado para mostrar la validación.
4. Realizar una compra y mostrar la boleta.
5. Abrir Pedidos, filtrar, ordenar por fecha y editar la descripción de un pedido.
6. Abrir Gráficos y cambiar entre ventas, barras y pastel.

## Diapositiva 10 — Cierre y preguntas
- Logros: CRUD completo, GUI de siete paneles, compra con boleta, estadísticas y documentación.
- Agradecimientos y preguntas.

## Tips para la exposición
- No mostrar la base de datos directamente; usar la GUI.
- Tener `seed.py` ejecutado para no perder tiempo cargando datos.
- Ensayar la demo: cada acción debe tener un mensaje de éxito visible.
- Si preguntan por mejoras futuras: edición de los detalles de un pedido (cantidades y menús), reportes PDF y multiusuario.
