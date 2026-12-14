from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db
from .forms import GastoForm
from models.categoria import Categoria
from servicios.servicio_gasto import ServicioGasto
from servicios.servicio_financiero import ServicioFinanciero
from datetime import date
from models.gasto import Gasto


gastos = Blueprint(
    "gastos",
    __name__,
    template_folder="templates"
)


@gastos.route("/gastos/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():

    form = GastoForm()

    categorias = Categoria.query.filter_by(
        usuario_id=current_user.id_usuario,
        tipo="gasto",
        activa=True
    ).order_by(Categoria.nombre).all()

    form.categoria_id.choices = [
        (categoria.id_categoria, categoria.nombre)
        for categoria in categorias
    ]

    origen = request.args.get("origen")
    fecha_actual = date.today()

    mes = request.args.get("mes", fecha_actual.month, type=int)
    año = request.args.get("año", fecha_actual.year, type=int)

    if mes < 1 or mes > 12 or año < 2025:
        mes = fecha_actual.month
        año = fecha_actual.year

    if form.validate_on_submit():

        servicio = ServicioGasto()
        cantidad_meses = 1

        if form.repetir.data:
            cantidad_meses = form.cantidad_meses.data

        datos = {
            "monto": form.monto.data,
            "fecha": form.fecha.data,
            "descripcion": form.descripcion.data,
            "categoria_id": form.categoria_id.data,
            "usuario_id": current_user.id_usuario,
            "cantidad_meses": cantidad_meses
        }

        servicio.crear(datos)

        flash("El gasto se registró correctamente.", "success")

        if origen == "detalle":
            return redirect(
                url_for(
                    "detalle.gastos",
                    mes=mes,
                    año=año
                )
            )

        return redirect(url_for("gastos.nuevo"))

    if origen == "detalle":

        servicio = ServicioFinanciero()

        todos_los_gastos = Gasto.query.filter_by(
            usuario_id=current_user.id_usuario
        ).all()

        gastos_del_mes = [
            gasto for gasto in todos_los_gastos
            if gasto.fecha.year == año
            and gasto.fecha.month == mes
        ]

        gastos_por_categoria = servicio.gastos_por_mes(
            current_user.id_usuario,
            año,
            mes
        )
        comparacion_gastos = {
            item["categoria"]: item
            for item in servicio.comparar_gastos_mes_anterior(
                current_user.id_usuario,
                año,
                mes
            )
        }

        total_gastos = sum(gastos_por_categoria.values())

        return render_template(
            "detalle/detalle_gasto.html",
            gastos=gastos_del_mes,
            gastos_por_categoria=gastos_por_categoria,
            comparacion_gastos=comparacion_gastos,
            total_gastos=total_gastos,
            mes=mes,
            año=año,
            form=form,
            date=date,
            abrir_modal=True
        )

    return render_template(
        "gastos/nuevo.html",
        form=form,
        date=date
    )


@gastos.route("/gastos")
@login_required
def listar():
    return redirect(url_for("detalle.gastos"))

@gastos.route(
    "/gastos/<int:id_gasto>/editar",
    methods=["GET", "POST"]
)
@login_required
def editar(id_gasto):

    servicio = ServicioGasto()

    try:
        gasto = servicio.obtener_por_usuario(
            id_gasto,
            current_user.id_usuario
        )
    except ValueError:
        return "Gasto no encontrado", 404

    es_recurrente = bool(gasto.id_repeticion)

    mes = request.args.get("mes", type=int)
    año = request.args.get("año", type=int)

    form = GastoForm()

    categorias = Categoria.query.filter(
        Categoria.usuario_id == current_user.id_usuario,
        Categoria.tipo == "gasto",
        db.or_(
            Categoria.activa == True,
            Categoria.id_categoria == gasto.categoria_id
        )
    ).order_by(Categoria.nombre).all()

    form.categoria_id.choices = [
        (categoria.id_categoria, categoria.nombre)
        for categoria in categorias
    ]

    if form.validate_on_submit():

        datos = {
            "monto": form.monto.data,
            "fecha": form.fecha.data,
            "descripcion": form.descripcion.data,
            "categoria_id": form.categoria_id.data
        }

        servicio.actualizar(
            id_gasto,
            current_user.id_usuario,
            datos
        )

        if es_recurrente:
            flash(
                "El gasto y los futuros registros de la repetición se actualizaron correctamente.",
                "success"
            )
        else:
            flash(
                "El gasto se actualizó correctamente.",
                "success"
            )

        return redirect(
            url_for(
                "detalle.gastos",
                mes=mes,
                año=año
            )
        )

    if request.method == "GET":

        form.monto.data = gasto.monto
        form.fecha.data = gasto.fecha
        form.descripcion.data = gasto.descripcion
        form.categoria_id.data = gasto.categoria_id

    return render_template(
        "gastos/editar.html",
        form=form,
        gasto=gasto,
        mes=mes,
        año=año,
        date=date,
        es_recurrente=es_recurrente
    )


@gastos.route(
    "/gastos/<int:id_gasto>/eliminar",
    methods=["POST"]
)
@login_required
def eliminar(id_gasto):

    servicio = ServicioGasto()

    try:

        gasto = servicio.obtener_por_usuario(
            id_gasto,
            current_user.id_usuario
        )

        es_recurrente = bool(gasto.id_repeticion)

        servicio.eliminar(
            id_gasto,
            current_user.id_usuario
        )

    except ValueError:
        return "Gasto no encontrado", 404

    if es_recurrente:
        flash(
            "El gasto seleccionado y los futuros registros de la repetición se eliminaron correctamente.",
            "success"
        )
    else:
        flash(
            "El gasto se eliminó correctamente.",
            "success"
        )

    return redirect(
        url_for(
            "detalle.gastos",
            mes=request.args.get("mes", type=int),
            año=request.args.get("año", type=int)
        )
    )


@gastos.route(
    "/gastos/informacion/<int:anio>/<int:mes>", methods=["GET", "POST"]
)
@login_required
def informacion_mes(anio, mes):

    fecha_actual = date.today()

    # Validación del año y mes
    if mes < 1 or mes > 12 or anio < 2025:

        return redirect(
            url_for(
                "detalle.gastos",
                mes=fecha_actual.month,
                año=fecha_actual.year
            )
        )

    # Obtener los gastos del usuario
    todos_los_gastos = Gasto.query.filter_by(
        usuario_id=current_user.id_usuario
    ).all()

    # Filtrar los gastos correspondientes al mes
    gastos_del_mes = [
        gasto for gasto in todos_los_gastos
        if gasto.fecha.year == anio
        and gasto.fecha.month == mes
    ]

    # Instanciar el servicio financiero
    servicio = ServicioFinanciero()
    
        # Análisis de gastos hormiga
    analisis_hormiga = None
    limite_hormiga = None

    if request.method == "POST":

        limite_hormiga = request.form.get(
            "limite",
            type=float
        )

        if limite_hormiga is None or limite_hormiga <= 0:

            flash(
                "Ingresá un monto límite válido y mayor a cero.",
                "warning"
            )

        else:

            analisis_hormiga = servicio.gastos_menores_a_monto(
                current_user.id_usuario,
                anio,
                mes,
                limite_hormiga
            )

    # Analizar gastos de lunes a viernes y fines de semana
    analisis_dias = servicio.gastos_por_dia_semana(
        current_user.id_usuario,
        anio,
        mes
    )

    # Total gastado en el mes
    total_gastos = sum(
        gasto.monto for gasto in gastos_del_mes
    )

    # Porcentajes sobre el total mensual
    if total_gastos > 0:

        porcentaje_semana = (
            analisis_dias["semana"]["total"]
            / total_gastos
        ) * 100

        porcentaje_fin_de_semana = (
            analisis_dias["fin_de_semana"]["total"]
            / total_gastos
        ) * 100

    else:

        porcentaje_semana = 0
        porcentaje_fin_de_semana = 0

    # Promedio de gasto por movimiento
    if analisis_dias["semana"]["cantidad"] > 0:

        promedio_semana = (
            analisis_dias["semana"]["total"]
            / analisis_dias["semana"]["cantidad"]
        )

    else:

        promedio_semana = 0

    if analisis_dias["fin_de_semana"]["cantidad"] > 0:

        promedio_fin_de_semana = (
            analisis_dias["fin_de_semana"]["total"]
            / analisis_dias["fin_de_semana"]["cantidad"]
        )
    else:
        promedio_fin_de_semana = 0
    
    # Analizar frecuencia de gastos por categoría
    frecuencia_categorias = servicio.frecuencia_gastos_por_categoria(
        current_user.id_usuario,
        anio,
        mes
    )    
        

    return render_template(
        "gastos/informacion_mes.html",
        gastos=gastos_del_mes,
        mes=mes,
        año=anio,
        analisis_dias=analisis_dias,
        total_gastos=total_gastos,
        porcentaje_semana=porcentaje_semana,
        porcentaje_fin_de_semana=porcentaje_fin_de_semana,
        promedio_semana=promedio_semana,
        promedio_fin_de_semana=promedio_fin_de_semana,
        analisis_hormiga=analisis_hormiga,
        limite_hormiga=limite_hormiga,
        frecuencia_categorias=frecuencia_categorias
    )