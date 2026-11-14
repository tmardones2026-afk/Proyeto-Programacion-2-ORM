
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

## Estructura inicial

Proyecto-Programacion-2-ORM/
├── crud/
│   └── ingrediente_crud.py
├── database.py
├── models.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md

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
- Clientes, menús y pedidos: pendientes.
- Interfaz gráfica: pendiente.
- Estadísticas: pendientes.
- Integración general: pendiente.
