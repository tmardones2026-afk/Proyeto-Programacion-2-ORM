"""Consultas de apoyo para la interfaz gráfica.

Los CRUD de clientes, menús y pedidos provienen de las ramas del equipo.
Este módulo agrupa las consultas que usa la GUI: listados con datos del
cliente, eliminación de pedidos con detalle y estadísticas para los
gráficos. No reemplaza los CRUD originales.
"""

from datetime import date, datetime, timedelta


def _a_fecha_local(fecha):
    if fecha is None:
        return None
    if isinstance(fecha, datetime):
        if fecha.tzinfo is not None:
            return fecha.astimezone().date()
        return fecha.date()
    return fecha


def _restar_meses(anio: int, mes: int, cantidad: int):
    indice = anio * 12 + (mes - 1) - cantidad
    return indice // 12, indice % 12 + 1


def ventas_por_periodo(db: Session, periodo: str = "diario"):
    filas = db.query(Pedido.fecha_creacion, Pedido.total).all()
    hoy = date.today()

    if periodo == "diario":
        dias = 14
        inicio = hoy - timedelta(days=dias - 1)
        etiquetas = [
            (inicio + timedelta(days=i)).strftime("%d/%m")
            for i in range(dias)
        ]
        valores = [0.0] * dias

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            if inicio <= dia <= hoy:
                valores[(dia - inicio).days] += float(total or 0)

        return etiquetas, valores

    if periodo == "semanal":
        semanas = 8
        lunes_actual = hoy - timedelta(days=hoy.weekday())
        inicios = [
            lunes_actual - timedelta(weeks=semanas - 1 - i)
            for i in range(semanas)
        ]
        etiquetas = [
            f"Sem {inicio.strftime('%d/%m')}" for inicio in inicios
        ]
        valores = [0.0] * semanas

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            lunes = dia - timedelta(days=dia.weekday())

            if lunes in inicios:
                valores[inicios.index(lunes)] += float(total or 0)

        return etiquetas, valores

    if periodo == "mensual":
        meses = 12
        claves = [
            _restar_meses(hoy.year, hoy.month, i)
            for i in range(meses - 1, -1, -1)
        ]
        etiquetas = [
            f"{MESES_CORTOS[mes - 1]} {str(anio)[2:]}"
            for anio, mes in claves
        ]
        valores = [0.0] * meses

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            clave = (dia.year, dia.month)

            if clave in claves:
                valores[claves.index(clave)] += float(total or 0)

        return etiquetas, valores

    if periodo == "anual":
        fechas_validas = [
            _a_fecha_local(fecha)
            for fecha, _ in filas
            if _a_fecha_local(fecha) is not None
        ]
        anios = sorted({dia.year for dia in fechas_validas})

        if not anios:
            return [], []

        etiquetas = [str(anio) for anio in anios]
        valores = [0.0] * len(anios)

        for fecha, total in filas:
            dia = _a_fecha_local(fecha)
            if dia is None:
                continue

            valores[anios.index(dia.year)] += float(total or 0)

        return etiquetas, valores

    raise ValueError("Periodo de ventas no válido.")


def ingredientes_mas_usados(db: Session, limite: int = 8):
    uso = func.sum(
        DetallePedido.cantidad * MenuIngrediente.cantidad_requerida
    )
    filas = (
        db.query(Ingrediente.nombre, Ingrediente.unidad_medida, uso)
        .join(
            MenuIngrediente,
            MenuIngrediente.ingrediente_id == Ingrediente.id
        )
        .join(
            DetallePedido,
            DetallePedido.menu_id == MenuIngrediente.menu_id
        )
        .group_by(Ingrediente.id, Ingrediente.nombre, Ingrediente.unidad_medida)
        .order_by(uso.desc())
        .limit(limite)
        .all()
    )
    filas = list(reversed(filas))

    etiquetas = [
        f"{nombre} ({unidad})".strip() if unidad else nombre
        for nombre, unidad, _ in filas
    ]
    valores = [float(fila[2] or 0) for fila in filas]

    return etiquetas, valores
