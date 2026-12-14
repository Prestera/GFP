from datetime import date

from flask import Blueprint, render_template, request
from flask_login import login_required, current_user

from servicios.servicio_financiero import ServicioFinanciero


resumen = Blueprint(
    "resumen",
    __name__,
    template_folder="templates"
)


@resumen.route("/resumen")
@login_required
def mostrar():
    fecha_actual = date.today()
    servicio = ServicioFinanciero()

    # Obtener mes y año desde la URL.
    # Si no se reciben, usar el mes y año actuales.
    mes = request.args.get("mes", fecha_actual.month, type=int)
    año = request.args.get("año", fecha_actual.year, type=int)

    # Validar mes y año
    if mes < 1 or mes > 12 or año < 2025:
        mes = fecha_actual.month
        año = fecha_actual.year

    # Obtener gastos e ingresos del mes seleccionado
    gastos_del_mes = servicio.gastos_por_mes(
        current_user.id_usuario,
        año,
        mes
    )

    ingresos_del_mes = servicio.ingresos_por_mes(
        current_user.id_usuario,
        año,
        mes
    )

    # Calcular totales del mes
    total_gastos = sum(gastos_del_mes.values())
    total_ingresos = sum(ingresos_del_mes.values())

    balance_del_mes = total_ingresos - total_gastos

    # Evolución de los 12 meses del año seleccionado
    evolucion = servicio.evolucion_anual(
        current_user.id_usuario,
        año
    )

    return render_template(
        "resumen/resumen.html",
        total_gastos=total_gastos,
        total_ingresos=total_ingresos,
        balance=balance_del_mes,
        gastos_por_categoria=gastos_del_mes,
        gastos_del_mes=gastos_del_mes,
        ingresos_por_categoria=ingresos_del_mes,
        ingresos_del_mes=ingresos_del_mes,
        balance_del_mes=balance_del_mes,
        evolucion=evolucion,
        año=año,
        mes=mes
    )