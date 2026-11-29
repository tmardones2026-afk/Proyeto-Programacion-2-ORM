# Documentación del proyecto

Sistema de gestión para un restaurante desarrollado con Python, SQLAlchemy
(ORM), SQLite, CustomTkinter y Matplotlib.

## 1. Estructura y módulos

| Archivo / carpeta | Responsabilidad |
|---|---|
| `app.py` | Punto de entrada. Crea las tablas y lanza la interfaz. |
| `main.py` | Script de inicialización de la base de datos. |
| `database.py` | Configuración de SQLAlchemy (`engine`, `Base`, `SessionLocal`) y `confirmar_cambios`. |
| `models.py` | Modelos ORM: `Cliente`, `Ingrediente`, `Menu`, `MenuIngrediente`, `Pedido`, `DetallePedido`. |
| `graficos.py` | Funciones de generación de gráficos (ubicación solicitada por la pauta). |
| `compra.py` | Carrito y confirmación de compra; crea el pedido con sus detalles. |
| `boleta.py` | Generación del texto de la boleta. |
| `seed.py` | Carga de datos de ejemplo. |
| `crud/ingrediente_crud.py` | CRUD de ingredientes con nombres únicos. |
| `crud/cliente_crud.py` | CRUD de clientes con correo único (rama `PPasten`). |
| `crud/menu_crud.py` | CRUD de menús y recetas (rama `BArrué`). |
| `crud/pedido_crud.py` | CRUD de pedidos (rama `PPasten`). |
| `crud/estadistica_crud.py` | Consultas de apoyo para la GUI y los gráficos. |
| `gui/app.py` | Ventana principal, barra lateral y navegación entre paneles. |
| `gui/tema.py` | Paleta de colores y tipografías. |
| `gui/utilidades.py` | Formatos de moneda, fecha, número y conversión de entradas. |
| `gui/widgets/tabla.py` | Tabla reutilizable con ordenamiento por encabezado. |
| `gui/widgets/componentes.py` | Tarjetas, botones, campos y combos reutilizables. |
| `gui/widgets/ventana_boleta.py` | Ventana que muestra el texto de la boleta. |
| `gui/widgets/ventana_pedido.py` | Ventana para editar el cliente y la descripción de un pedido. |
| `gui/widgets/ventana_ayuda.py` | Ventana de ayuda rápida con pasos y consejos (F1). |
| `gui/paneles/*.py` | Los siete paneles de la interfaz. |

## 2. Modelos ORM (`models.py`)

### `Cliente`
- `id`, `nombre`, `correo` (único).
- Relación: `pedidos` (uno a muchos con `Pedido`).
- El nombre puede repetirse entre clientes distintos; el correo es el
  identificador único, tal como pide la pauta.

### `Ingrediente`
- `id`, `nombre`, `tipo`, `cantidad`, `unidad_medida`.
- Relación: `menus` (muchos a muchos con `Menu` a través de `MenuIngrediente`).
- Restricción: nombre único (esto también impide duplicar el par
  `(nombre, tipo)`).

### `Menu`
- `id`, `nombre`, `descripcion`, `precio`.
- Relaciones: `ingredientes` (receta) y `detalles_pedido`.
- La relación `ingredientes` usa `cascade="all, delete-orphan"` para permitir reemplazar la receta.

### `MenuIngrediente`
- Tabla intermedia con `menu_id`, `ingrediente_id` y `cantidad_requerida`.
- Restricción única: `(menu_id, ingrediente_id)`.

### `Pedido`
- `id`, `cliente_id`, `descripcion`, `total`, `fecha_creacion`, `cantidad_menus`.
- Relaciones: `cliente` y `detalles` (con `cascade="all, delete-orphan"`;
  al eliminar el pedido se eliminan sus detalles).
- `fecha_creacion` se guarda en hora local del equipo.

### `DetallePedido`
- `pedido_id`, `menu_id`, `cantidad`, `precio_unitario`.

## 3. CRUDs

### `crud/ingrediente_crud.py`
- `crear_ingrediente(db, nombre, tipo, cantidad, unidad_medida)`: valida campos obligatorios, cantidad no negativa y duplicados por nombre/tipo.
- `listar_ingredientes(db)`: ordenados por nombre.
- `obtener_ingrediente(db, id)`: búsqueda por ID.
- `actualizar_ingrediente(...)`: valida duplicados excluyendo el registro actual.
- `eliminar_ingrediente(db, id)`: bloquea la eliminación si existen relaciones.

### `crud/cliente_crud.py`
- `validar_correo(correo)`: valida formato con expresión regular.
- `crear_cliente(db, nombre, correo)`: normaliza y rechaza correos duplicados.
- `listar_clientes(db)`: ordenados por nombre.
- `buscar_cliente(db, id)`: lanza `ValueError` si no existe.
- `actualizar_cliente(db, id, nombre, correo)`: evita correos repetidos en otros clientes.
- `eliminar_cliente(db, id)`: bloquea si tiene pedidos asociados.

### `crud/menu_crud.py`
- `crear_menu(db, nombre, descripcion, precio, ingredientes)`: `ingredientes` es una lista de dicts `{"ingrediente_id", "cantidad_requerida"}` y debe contener al menos un elemento.
- `listar_menus(db)`: carga menús con sus ingredientes.
- `obtener_menu_por_id(db, id)`: menú con relaciones cargadas.
- `actualizar_menu(db, id, nombre, descripcion, precio)`: datos básicos.
- `reemplazar_ingredientes_menu(db, id, ingredientes)`: reemplaza toda la receta.
- `agregar_o_actualizar_ingrediente_menu(...)` y `quitar_ingrediente_menu(...)`: edición parcial.
- `eliminar_menu(db, id)`: elimina menú y sus asociaciones.
- `calcular_compra_menus(db, items)`: calcula totales e ingredientes requeridos.

### `crud/pedido_crud.py`
- `crear_pedido(db, cliente_id, descripcion, total, cantidad_menus)`.
- `listar_pedidos(db)`, `listar_pedidos_por_cliente(db, cliente_id)`,
  `buscar_pedido(db, id)`.
- `actualizar_pedido(db, id, cliente_id, descripcion, total=None,
  cantidad_menus=None)`: permite editar cliente y descripción aunque el
  pedido tenga detalles; el total y la cantidad solo se editan en pedidos
  sin detalles, porque en los pedidos de compra se derivan de ellos.
- `eliminar_pedido(db, id)`: elimina el pedido y sus detalles en cascada.

### `crud/estadistica_crud.py`
- `contar_pedidos_por_cliente(db)`: diccionario `cliente_id -> total`.
- `listar_pedidos_detallados(db, cliente_id=None)`: pedidos con nombre/correo del cliente.
- `eliminar_pedido_completo(db, id)`: alias de compatibilidad de
  `eliminar_pedido` (los detalles se borran en cascada).
- `ventas_por_periodo(db, periodo)`: diario, semanal, mensual y anual.
- `menus_mas_comprados(db, limite)` e `ingredientes_mas_usados(db, limite)`.
- `resumen_general(db)`: totales para tarjetas.

## 4. Flujo de compra

1. El usuario selecciona un cliente y agrega menús al carrito en `gui/paneles/compra.py`.
2. `compra.confirmar_compra(db, cliente_id, carrito)` valida el carrito, crea el `Pedido`, sus `DetallePedido` y hace commit.
3. `boleta.generar_boleta(db, pedido_id)` devuelve el texto del comprobante.
4. `VentanaBoleta` muestra el texto y permite copiarlo.

## 5. Gráficos

- `graficos.py` (raíz) expone consultas y creadores de figuras.
- `gui/paneles/graficos.py` usa Matplotlib para mostrar:
  - Ventas diarias, semanales, mensuales y anuales.
  - Menús más comprados (barras y pastel).
  - Ingredientes más usados.

## 6. Validaciones y manejo de errores

- Campos obligatorios: se valida `strip()` antes de guardar.
- Números: `parse_numero` rechaza textos no numéricos; se validan rangos (>=0 o >0 según el caso).
- Correo: formato y unicidad.
- Ingredientes: nombre único (lo que también evita duplicar nombre/tipo).
- Clientes: correo único; el nombre puede repetirse entre personas distintas.
- Todas las operaciones de base de datos capturan `ValueError` y errores inesperados con `messagebox`.

## 7. Ayuda y navegación de la interfaz

La ventana principal (`gui/app.py`) muestra los módulos numerados en la barra
lateral y un subtítulo que explica qué se hace en cada panel. El orden sugerido
es Ingredientes → Menús → Clientes → Compra → Pedidos → Gráficos.

La ayuda rápida se abre desde tres lugares:

- Botón **? Ayuda** en la cabecera.
- Botón **Ver ayuda rápida** al pie de la barra lateral.
- Tecla **F1**.

`VentanaAyuda` es un `CTkToplevel` no modal: explica cada panel, las
validaciones (campos vacíos, números negativos, duplicados) y el uso de las
tablas ordenables. La aplicación mantiene una sola instancia de la ventana y
la enfoca si ya estaba abierta.

## 8. Ejecución

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python main.py
python seed.py          # opcional
python app.py
```
