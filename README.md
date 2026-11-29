# Proyecto Programación 2 - ORM

## Descripción
Sistema de gestión de restaurante desarrollado en Python.

Permite administrar clientes, ingredientes, menús y pedidos,
registrar compras, generar boletas y visualizar estadísticas.

## Tecnologías
- Python
- SQLAlchemy ORM
- SQLite
- CustomTkinter
- Matplotlib
- Git y GitHub

## Instalación

### 1. Clonar el repositorio
```bash
git clone https://github.com/tmardones2026-afk/Proyeto-Programacion-2-ORM.git
```

### 2. Entrar a la carpeta
```bash
cd Proyeto-Programacion-2-ORM
```

### 3. Crear el entorno virtual
```bash
python -m venv .venv
```

### 4. Activar el entorno virtual (Windows)
```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Instalar dependencias
```bash
python -m pip install -r requirements.txt
```

### 6. Crear las tablas
```bash
python main.py
```

### 7. (Opcional) Cargar datos de ejemplo
```bash
python seed.py
```

### 8. Ejecutar la interfaz gráfica
```bash
python app.py
```

## Estructura del proyecto

```text
Proyecto-Programacion-2-ORM/
├── app.py                        # Punto de entrada de la interfaz gráfica
├── seed.py                       # Datos de ejemplo para probar/demostrar
├── compra.py                     # Carrito y confirmación de compra (equipo)
├── boleta.py                     # Generación de boleta en texto (equipo)
├── crud/
│   ├── ingrediente_crud.py
│   ├── cliente_crud.py           # CRUD de clientes (rama PPasten)
│   ├── menu_crud.py              # CRUD de menús (rama BArrué)
│   ├── pedido_crud.py            # CRUD de pedidos (rama PPasten)
│   └── estadistica_crud.py       # Consultas y estadísticas para la GUI
├── gui/
│   ├── app.py                    # Ventana principal y navegación
│   ├── tema.py                   # Colores y tipografías
│   ├── utilidades.py             # Formatos de moneda, fecha y números
│   ├── widgets/
│   │   ├── tabla.py              # Tabla reutilizable (Treeview)
│   │   ├── componentes.py        # Tarjetas, botones, campos y combos
│   │   ├── ventana_boleta.py     # Ventana de boleta
│   │   ├── ventana_pedido.py     # Edición de cliente/descripción de un pedido
│   │   └── ventana_ayuda.py      # Ayuda rápida (F1)
│   └── paneles/
│       ├── inicio.py
│       ├── ingredientes.py
│       ├── menus.py
│       ├── clientes.py
│       ├── compra.py
│       ├── pedidos.py
│       └── graficos.py
├── database.py
├── models.py
├── graficos.py                   # Funciones de gráficos (ubicación de la pauta)
├── main.py
├── UML.pdf                       # Diagrama de clases actualizado
├── docs/
│   ├── DOCUMENTACION.md          # Documentación detallada por módulo/función
│   ├── PRESENTACION.md           # Propuesta de presentación
│   ├── GUIA_DEFENSA.md           # Guía paso a paso para la demo en vivo
│   └── generar_uml.py            # Generador del diagrama UML
├── requirements.txt
├── .gitignore
└── README.md
```

## Interfaz gráfica

La aplicación se abre con `python app.py` y cuenta con una barra lateral
para navegar entre los módulos:

| Panel | Funcionalidad |
|---|---|
| Inicio | Resumen de clientes, menús, ingredientes, pedidos, ventas y stock bajo |
| Ingredientes | CRUD completo con búsqueda, nombre único y control de stock |
| Menús | CRUD con nombre, descripción, precio y receta de ingredientes |
| Clientes | CRUD completo con búsqueda y validación de correo único |
| Compra | Selección de cliente, carrito de menús, boleta y guardado del pedido |
| Pedidos | Historial filtrable por cliente, detalle/boleta, edición y eliminación |
| Gráficos | Ventas diarias, semanales, mensuales y anuales; menús más vendidos e ingredientes más usados |

Los gráficos se generan con Matplotlib y los datos se guardan en SQLite
mediante SQLAlchemy. La navegación está numerada y cada panel muestra una
descripción clara de su propósito. Además, hay un botón **Ayuda** en la
cabecera y otro en la barra lateral; también se puede abrir con **F1**.
La ventana de ayuda explica los pasos, las validaciones y los atajos.

## Guía rápida de uso

1. **Ingredientes**: agrega el inventario base con nombre, tipo, cantidad y unidad de medida.
2. **Menús**: crea un menú, asígnale un precio y agrega sus ingredientes con la cantidad requerida.
3. **Clientes**: registra nombre y correo electrónico (el correo no se puede repetir).
4. **Compra**: selecciona el cliente, agrega menús al carrito y genera la boleta; el pedido queda guardado.
5. **Pedidos**: filtra por cliente, revisa la boleta, edita el cliente/descripción o elimina un pedido.
6. **Gráficos**: elige ventas diarias, semanales, mensuales o anuales, menús más vendidos o ingredientes más usados.

Para la demostración se recomienda ejecutar `python seed.py` y luego crear
un par de registros en vivo.

## Distribución del equipo

Integrante 1 - Líder: Tomás Mardones
- Base de datos y modelos ORM.
- CRUD de ingredientes.
- Validaciones e integración.

Integrante 2: Paula Pasten
- CRUD de clientes.
- Gestión de pedidos y compras.
- Generación de boletas.

Integrante 3: Diego Vasquez
- Interfaz gráfica con CustomTkinter.
- Formularios, tablas y navegación.

Integrante 4: Benjamin Arrue
- CRUD de menús.
- Estadísticas y gráficos con Matplotlib.

## Reglas de trabajo
1. Cada integrante trabaja en su propia rama.
2. No modificar directamente la rama main.
3. Crear un Pull Request para integrar cambios.
4. Probar las funcionalidades antes de subirlas.
5. Coordinar cambios en los modelos ORM.

## Entregables
- Código fuente: este repositorio.
- Diagrama UML actualizado: `UML.pdf` (generado desde `models.py` y los CRUD con `python docs/generar_uml.py`).
- Documentación detallada: `docs/DOCUMENTACION.md`.
- Propuesta de presentación: `docs/PRESENTACION.md`.
- Guía para la defensa: `docs/GUIA_DEFENSA.md`.
- Enlace: https://github.com/tmardones2026-afk/Proyeto-Programacion-2-ORM.git

## Estado del proyecto
- Base de datos: implementada.
- Modelos ORM: implementados.
- CRUD de ingredientes: implementado y probado.
- CRUD de clientes: implementado y probado.
- CRUD de menús: implementado y probado.
- CRUD de pedidos: crear (desde Compra), listar/filtrar, editar y eliminar.
- Interfaz gráfica: implementada (7 paneles).
- Estadísticas: implementadas con Matplotlib.
- Integración general: implementada y probada.
