# Guía de uso en la defensa

Documento de bolsillo para la demostración en vivo. Está pensado para una
exposición de **15 minutos + 5 minutos de preguntas**: la demo dura **6-7 min**
y el resto se usa para arquitectura, UML y cierre.

---

## 1. Antes de empezar (5 min antes)

En la carpeta del proyecto, en PowerShell:

```powershell
python main.py
python seed.py
python app.py
```

- `main.py` crea las tablas si no existen.
- `seed.py` deja clientes, ingredientes, menús y pedidos de ejemplo. Es seguro ejecutarlo más de una vez.
- `app.py` abre la interfaz.

Checklist rápido:

- [ ] La ventana abre con el panel **Inicio** y el resumen con números.
- [ ] La fecha aparece arriba a la derecha.
- [ ] El botón **? Ayuda** abre la ventana de ayuda; ciérrala con **Entendido**.
- [ ] Maximiza la ventana si el proyector es grande.
- [ ] Ten el archivo `UML.pdf` abierto en otro monitor o listo para mostrar.

**Regla de oro:** no mostrar la base de datos ni el código durante la demo. Todo se hace desde la GUI.

---

## 2. Guion minuto a minuto

| Tiempo | Acción en pantalla | Qué decir |
|---|---|---|
| 0:00-0:30 | Panel **Inicio** | “Este es el tablero principal: clientes, menús, ingredientes, pedidos, ventas y stock bajo. Desde aquí también puedo ir a una compra nueva o a las estadísticas.” |
| 0:30-1:30 | **Ingredientes** → `+ Nuevo ingrediente` | “Primero registramos el inventario. Cada ingrediente tiene nombre, tipo, cantidad y unidad de medida.” |
| 1:30-2:00 | Repetir el mismo ingrediente | “Si repito el nombre, el sistema lo rechaza. Así evitamos duplicados en el inventario.” |
| 2:00-3:00 | **Menús** → `+ Nuevo menú` | “Luego armamos la receta: nombre, descripción, precio y al menos un ingrediente con su cantidad requerida.” |
| 3:00-3:40 | **Clientes** → `+ Nuevo cliente` | “Registramos al cliente. El correo debe ser único; el nombre puede repetirse.” |
| 3:40-4:00 | Repetir el correo | “Si el correo ya existe, aparece un mensaje claro. No se guarda el registro.” |
| 4:00-5:15 | **Compra** → seleccionar cliente y menú → `Agregar al carrito` → `Generar boleta y guardar pedido` | “Acá se concreta la venta: el pedido y sus detalles se guardan en una sola transacción y se genera la boleta.” |
| 5:15-5:45 | Ventana **Boleta generada** → `Copiar texto` → `Cerrar` | “La boleta es un comprobante real con el detalle, cantidades, precios y total.” |
| 5:45-6:30 | **Pedidos** → filtrar → `Ver boleta` / `Editar` | “El historial se puede filtrar y ordenar haciendo clic en los encabezados. Doble clic o ‘Ver boleta’ recupera el comprobante; ‘Editar’ permite cambiar el cliente o la descripción.” |
| 6:30-7:15 | **Gráficos** → cambiar el desplegable | “Por último, las estadísticas: ventas por periodo, menús más comprados e ingredientes más usados.” |

Si quieres cerrar antes, **no saltes** la compra, la boleta y los gráficos: son los requisitos más visibles de la pauta.

---

## 3. Datos sugeridos para la demo

Usa estos valores para que todo sea predecible:

### Ingrediente

| Campo | Valor |
|---|---|
| Nombre | `Aceite de oliva` |
| Tipo | `Condimento` |
| Cantidad | `2` |
| Unidad de medida | `Litros` |

Botón: **Guardar ingrediente**.
Mensaje esperado abajo a la izquierda: `Ingrediente creado correctamente.`

Para probar el duplicado, vuelve a presionar **+ Nuevo ingrediente** y repite exactamente los mismos datos.
Mensaje esperado: `Ya existe un ingrediente con ese nombre.`

### Menú

| Campo | Valor |
|---|---|
| Nombre | `Menú Demo` |
| Descripción | `Plato de prueba para la demostración` |
| Precio (CLP) | `4900` |
| Ingrediente | `Aceite de oliva`, cantidad `0.5` → **Agregar** |

Botón: **Guardar menú**.
Mensaje esperado: `Menú creado correctamente.`

### Cliente

| Campo | Valor |
|---|---|
| Nombre completo | `Cliente Demo` |
| Correo electrónico | `demo@correo.cl` |

Botón: **Guardar cliente**.
Mensaje esperado: `Cliente creado correctamente.`

Para probar el duplicado, usa `demo@correo.cl` en mayúsculas: `DEMO@CORREO.CL`.
Mensaje esperado: `Ya existe un cliente con ese correo.`

### Compra

| Campo | Valor |
|---|---|
| Cliente que realiza el pedido | `Cliente Demo (#...)` |
| Menú disponible | `Completo Italiano` |
| Cantidad | `2` |

Botón: **Agregar al carrito** → el total debe mostrar `$7.000`.
Botón: **Generar boleta y guardar pedido**.
Mensaje esperado: `Pedido #N registrado correctamente.`

---

## 4. Cómo explicar cada validación

| Situación | Mensaje que aparece | Frase para el jurado |
|---|---|---|
| Nombre o correo vacío | `Todos los campos son obligatorios.` | “Validamos antes de tocar la base de datos.” |
| Correo sin `@` | `El correo electrónico no es válido.` | “El formato se valida con expresión regular.” |
| Correo repetido | `Ya existe un cliente con ese correo.` | “El correo es único incluso si cambia mayúsculas.” |
| Ingrediente repetido | `Ya existe un ingrediente con ese nombre.` | “Tenemos restricción a nivel CRUD y a nivel modelo.” |
| Precio negativo o cero | `El precio del menú debe ser mayor a 0.` | “No se permiten montos inválidos.” |
| Menú sin ingredientes | `El menú debe tener al menos un ingrediente.` | “Una receta siempre necesita al menos un insumo.” |
| Cantidad negativa en ingrediente | `La cantidad no puede ser negativa.` | “Evitamos stock y cantidades imposibles.” |

No hace falta mostrar todas en vivo. Muestra **una de ingredientes** y **una de correo**; las demás se mencionan.

---

## 5. Atajos y detalles que suman

- **F1** abre la ayuda rápida. Menciónalo: “También pensamos en la usabilidad.”
- Los botones del menú lateral están numerados para sugerir el orden de trabajo.
- Cada panel tiene un subtítulo que dice qué hacer ahí.
- Las tablas se ordenan haciendo clic en el encabezado.
- Los mensajes de éxito/error aparecen en la **barra de estado** (abajo a la izquierda) o en un cuadro de diálogo.
- En **Pedidos**, el botón **Actualizar** recarga la lista después de una compra.

---

## 6. Si algo sale mal

| Problema | Solución rápida |
|---|---|
| No hay clientes en el combo de Compra | Ve a **Clientes** y crea uno, o ejecuta `python seed.py` y presiona **Actualizar listas**. |
| El carrito no muestra el total | Agrega al menos un menú y revisa que la cantidad sea mayor a cero. |
| La boleta no aparece | Revisa que haya un cliente seleccionado y el carrito no esté vacío. |
| Los gráficos están en cero | Ejecuta `python seed.py` antes de la demo o haz una compra en vivo. |
| La ventana no responde | Espera un segundo; las consultas son locales y terminan rápido. |
| Se repite un nombre de menú | Usa otro nombre, por ejemplo `Menú Demo 2`. |

**Si hay un error visible:** no lo ocultes. Di: “Justamente acá se ve el control de errores: el sistema avisa y no guarda datos inválidos.”

---

## 7. Cierre sugerido (30 segundos)

> “Con esto cubrimos los cinco puntos de la pauta: modelos ORM con sus relaciones, CRUD completos con validaciones, recetas de menús, compra con boleta e historial, y estadísticas gráficas. Todo quedó documentado en `docs/DOCUMENTACION.md` y el diagrama actualizado en `UML.pdf`. Quedamos abiertos a preguntas.”

Si preguntan por mejoras futuras:

- Exportación de boletas a PDF.
- Control de usuarios y permisos.
- Reportes descargables y dashboard web.
