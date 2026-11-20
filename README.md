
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
git clone URL_DEL_REPOSITORIO <- pega la url de tu repositorio aqui!

### 2. Entrar a la carpeta
cd Proyecto-Programacion-2-ORM

### 3. Crear el entorno virtual
python -m venv .venv

### 4. Activar el entorno virtual (Windows)
.\.venv\Scripts\Activate.ps1

### 5. Instalar dependencias
python -m pip install -r requirements.txt

### 6. Crear las tablas
python main.py

### 7. (Opcional) Cargar datos de ejemplo
python seed.py

### 8. Ejecutar la interfaz gráfica
python app.py

## Estructura del proyecto

Proyecto-Programacion-2-ORM/
├── app.py                  # Punto de entrada de la interfaz gráfica
├── seed.py                 # Datos de ejemplo para probar/demostrar
├── crud/
│   ├── ingrediente_crud.py
│   ├── cliente_crud.py
│   ├── menu_crud.py
│   └── pedido_crud.py      # Pedidos y consultas de estadísticas
├── gui/
│   ├── app.py              # Ventana principal y navegación
│   ├── tema.py             # Colores y tipografías
│   ├── utilidades.py       # Formatos de moneda, fecha y números
│   ├── widgets/
│   │   ├── tabla.py        # Tabla reutilizable (Treeview)
│   │   ├── componentes.py  # Tarjetas, botones, campos y combos
│   │   └── boleta.py       # Ventana de boleta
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
├── main.py
├── requirements.txt
├── .gitignore
└── README.md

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
| Pedidos | Historial filtrable por cliente, detalle/boleta y eliminación |
| Gráficos | Ventas diarias, semanales, mensuales y anuales; menús más vendidos e ingredientes más usados |

Los gráficos se generan con Matplotlib y los datos se guardan en SQLite
mediante SQLAlchemy.

## Distribución del equipo

Integrante 1 - Líder:
- Base de datos y modelos ORM.
- CRUD de ingredientes.
- Validaciones e integración.

Integrante 2:
- CRUD de clientes.
- Gestión de pedidos y compras.
- Generación de boletas.

Integrante 3:
- Interfaz gráfica con CustomTkinter.
- Formularios, tablas y navegación.

Integrante 4:
- CRUD de menús.
- Estadísticas y gráficos con Matplotlib.

## Reglas de trabajo
1. Cada integrante trabaja en su propia rama.
2. No modificar directamente la rama main.
3. Crear un Pull Request para integrar cambios.
4. Probar las funcionalidades antes de subirlas.
5. Coordinar cambios en los modelos ORM.

## Estado del proyecto
- Base de datos: implementada.
- Modelos ORM: implementados.
- CRUD de ingredientes: implementado y probado.
- CRUD de clientes: implementado y probado.
- CRUD de menús: implementado y probado.
- CRUD de pedidos: implementado y probado.
- Interfaz gráfica: implementada (7 paneles).
- Estadísticas: implementadas con Matplotlib.
- Integración general: implementada y probada.
