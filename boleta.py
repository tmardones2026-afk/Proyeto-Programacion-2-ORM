
from models import Pedido


# GENERAR BOLETA
def generar_boleta(db, pedido_id):

    # 1. Buscar el pedido
    pedido = db.get(Pedido, pedido_id)

    if pedido is None:
        raise ValueError("El pedido no existe.")

    # 2. Obtener los datos del cliente
    cliente = pedido.cliente

    # 3. Preparar el encabezado
    fecha = pedido.fecha_creacion.strftime(
        "%d/%m/%Y %H:%M"
    )

    lineas = [
        "================================",
        "       RESTAURANTE",
        "     COMPROBANTE DE COMPRA",
        "================================",
        f"Pedido N°: {pedido.id}",
        f"Cliente: {cliente.nombre}",
        f"Fecha (UTC): {fecha}",
        "--------------------------------",
        "PRODUCTOS:",
        ""
    ]

    # 4. Recorrer los detalles del pedido
    total_calculado = 0

    for detalle in pedido.detalles:

        nombre = detalle.menu.nombre
        cantidad = detalle.cantidad
        precio = detalle.precio_unitario

        subtotal = cantidad * precio
        total_calculado += subtotal

        lineas.append(f"{nombre}")
        lineas.append(
            f"  {cantidad} x ${precio:,.0f}"
            f" = ${subtotal:,.0f}"
        )


# Verificar que el total coincida con los detalles
    if abs(total_calculado - pedido.total) > 0.01:
        raise ValueError(
            "El total del pedido no coincide "
            "con la suma de sus detalles."
        )


    # 5. Agregar el total
    lineas.extend([
        "--------------------------------",
        f"Cantidad de unidades: {pedido.cantidad_menus}",
        f"TOTAL: ${pedido.total:,.0f}",
        "================================",
        "   Gracias por su compra",
        "================================"
    ])

    # 6. Unir las líneas en un solo texto
    boleta = "\n".join(lineas)

    return boleta
