from datetime import date, timedelta
import calendar

from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from models.categoria import Categoria
from servicios.servicio_financiero import ServicioFinanciero


dashboard = Blueprint(
    "dashboard",
    __name__,
    template_folder="templates"
)


@dashboard.route("/")
@login_required
def inicio():
    fecha_actual = date.today()
    servicio = ServicioFinanciero()
    
    tiene_categorias = Categoria.query.filter_by(
        usuario_id=current_user.id_usuario,
        activa=True
        ).first() is not None

    periodo = request.args.get("periodo", "mes_actual")
    error_periodo = None

    # Por defecto: desde el primer día del mes hasta hoy
    desde = fecha_actual.replace(day=1)
    hasta = fecha_actual

    if periodo == "ultimos15":
        desde = fecha_actual - timedelta(days=14)
        hasta = fecha_actual

    elif periodo == "mes_anterior":
        primer_dia_mes_actual = fecha_actual.replace(day=1)
        hasta = primer_dia_mes_actual - timedelta(days=1)
        desde = hasta.replace(day=1)

    elif periodo == "personalizado":
        desde_texto = request.args.get("desde", "")
        hasta_texto = request.args.get("hasta", "")

        try:
            desde = date.fromisoformat(desde_texto)
            hasta = date.fromisoformat(hasta_texto)
        except ValueError:
            error_periodo = "Ingresá un rango de fechas válido."

    # Validar rango y fechas futuras
    if not error_periodo:
        if desde > hasta:
            error_periodo = "La fecha desde no puede ser posterior a la fecha hasta."

        elif desde > fecha_actual or hasta > fecha_actual:
            error_periodo = "No se pueden consultar fechas futuras."

    # Si el período es inválido, volver al mes actual
    if error_periodo:
        periodo = "mes_actual"
        desde = fecha_actual.replace(day=1)
        hasta = fecha_actual

    # Calcular movimientos del período
    gastos = servicio.gastos_por_rango(
        current_user.id_usuario,
        desde,
        hasta
    )

    ingresos = servicio.ingresos_por_rango(
        current_user.id_usuario,
        desde,
        hasta
    )

    total_gastos = sum(gastos.values())
    total_ingresos = sum(ingresos.values())
    balance = total_ingresos - total_gastos

    # Texto visible del período
    if periodo == "mes_actual":
        nombre_periodo = "Mes actual"
    elif periodo == "ultimos15":
        nombre_periodo = "Últimos 15 días"
    elif periodo == "mes_anterior":
        nombre_periodo = "Mes anterior"
    else:
        nombre_periodo = "Período personalizado"

    return render_template(
        "dashboard/dashboard.html",
        total_ingresos=total_ingresos,
        total_gastos=total_gastos,
        balance=balance,
        periodo=periodo,
        nombre_periodo=nombre_periodo,
        desde=desde,
        hasta=hasta,
        error_periodo=error_periodo,
        date=date,
        tiene_categorias=tiene_categorias
    )