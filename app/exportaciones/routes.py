from datetime import date
from flask import Blueprint, request, send_file
from flask_login import login_required, current_user
from servicios.servicio_exportacion_pdf import ServicioExportacionPDF
from servicios.servicio_exportacion_excel import ServicioExportacionExcel


exportaciones = Blueprint(
    "exportaciones",
    __name__
)

def obtener_periodo():
    fecha_actual = date.today()

    mes = request.args.get(
        "mes",
        fecha_actual.month,
        type=int
    )

    año = request.args.get(
        "año",
        fecha_actual.year,
        type=int
    )

    if mes < 1 or mes > 12 or año < 2025:
        mes = fecha_actual.month
        año = fecha_actual.year

    return año, mes


@exportaciones.route("/exportar/pdf")
@login_required
def exportar_pdf():
    año, mes = obtener_periodo()
    servicio = ServicioExportacionPDF()

    archivo = servicio.generar(
        current_user.id_usuario,
        año,
        mes
    )

    return send_file(
        archivo,
        as_attachment=True,
        download_name=f"resumen_financiero_{año}_{mes:02d}.pdf",
        mimetype="application/pdf"
    )


@exportaciones.route("/exportar/excel")
@login_required
def exportar_excel():
    año, mes = obtener_periodo()

    servicio = ServicioExportacionExcel()

    archivo = servicio.generar(
        current_user.id_usuario,
        año,
        mes
    )

    return send_file(
        archivo,
        as_attachment=True,
        download_name=f"resumen_financiero_{año}_{mes:02d}.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
