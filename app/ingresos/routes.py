from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_required, current_user
from models import db
from .forms import IngresoForm
from models.categoria import Categoria
from servicios.servicio_ingreso import ServicioIngreso
from datetime import date
from models.ingreso import Ingreso
from servicios.servicio_financiero import ServicioFinanciero


ingresos = Blueprint(
    "ingresos",
    __name__,
    template_folder="templates"
)


@ingresos.route("/ingresos/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():

    form = IngresoForm()

    categorias = Categoria.query.filter_by(
        usuario_id=current_user.id_usuario,
        tipo="ingreso",
        activa=True
    ).order_by(
        db.case(
            (db.func.lower(Categoria.nombre) == "sueldo", 0),
            else_=1
        ),
        Categoria.nombre
    ).all()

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

        servicio = ServicioIngreso()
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

        flash("El ingreso se registró correctamente.", "success")

        if origen == "detalle":
            return redirect(
                url_for(
                    "detalle.ingresos",
                    mes=mes,
                    año=año
                )
            )

        return redirect(url_for("ingresos.nuevo"))

    if origen == "detalle":

        servicio = ServicioFinanciero()

        todos_los_ingresos = Ingreso.query.filter_by(
            usuario_id=current_user.id_usuario
        ).all()

        ingresos_del_mes = [
            ingreso for ingreso in todos_los_ingresos
            if ingreso.fecha.year == año
            and ingreso.fecha.month == mes
        ]

        ingresos_por_categoria = servicio.ingresos_por_mes(
            current_user.id_usuario,
            año,
            mes
        )
        comparacion_ingresos = {
            item["categoria"]: item
            for item in servicio.comparar_ingresos_mes_anterior(
                current_user.id_usuario,
                año,
                mes
            )
        }

        total_ingresos = sum(ingresos_por_categoria.values())

        return render_template(
            "detalle/detalle_ingreso.html",
            ingresos=ingresos_del_mes,
            ingresos_por_categoria=ingresos_por_categoria,
            comparacion_ingresos=comparacion_ingresos,
            total_ingresos=total_ingresos,
            mes=mes,
            año=año,
            form=form,
            date=date,
            abrir_modal=True
        )

    return render_template(
        "ingresos/nuevo.html",
        form=form,
        date=date
    )


@ingresos.route("/ingresos")
@login_required
def listar():
    return redirect(url_for("detalle.ingresos"))

@ingresos.route(
    "/ingresos/<int:id_ingreso>/editar",
    methods=["GET", "POST"]
)
@login_required
def editar(id_ingreso):

    servicio = ServicioIngreso()

    try:
        ingreso = servicio.obtener_por_usuario(
            id_ingreso,
            current_user.id_usuario
        )
    except ValueError:
        return "Ingreso no encontrado", 404

    es_recurrente = bool(ingreso.id_repeticion)

    mes = request.args.get("mes", type=int)
    año = request.args.get("año", type=int)

    form = IngresoForm()

    categorias = Categoria.query.filter(
        Categoria.usuario_id == current_user.id_usuario,
        Categoria.tipo == "ingreso",
        db.or_(
            Categoria.activa == True,
            Categoria.id_categoria == ingreso.categoria_id
        )
    ).order_by(
        db.case(
            (db.func.lower(Categoria.nombre) == "sueldo", 0),
            else_=1
        ),
        Categoria.nombre
    ).all()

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
            id_ingreso,
            current_user.id_usuario,
            datos
        )

        if es_recurrente:
            flash(
                "El ingreso y los futuros registros de la repetición se actualizaron correctamente.",
                "success"
            )
        else:
            flash(
                "El ingreso se actualizó correctamente.",
                "success"
            )

        return redirect(
            url_for(
                "detalle.ingresos",
                mes=mes,
                año=año
            )
        )

    if request.method == "GET":

        form.monto.data = ingreso.monto
        form.fecha.data = ingreso.fecha
        form.descripcion.data = ingreso.descripcion
        form.categoria_id.data = ingreso.categoria_id

    return render_template(
        "ingresos/editar.html",
        form=form,
        ingreso=ingreso,
        mes=mes,
        año=año,
        date=date,
        es_recurrente=es_recurrente
    )


@ingresos.route(
    "/ingresos/<int:id_ingreso>/eliminar",
    methods=["POST"]
)
@login_required
def eliminar(id_ingreso):

    servicio = ServicioIngreso()

    try:

        ingreso = servicio.obtener_por_usuario(
            id_ingreso,
            current_user.id_usuario
        )

        es_recurrente = bool(ingreso.id_repeticion)

        servicio.eliminar(
            id_ingreso,
            current_user.id_usuario
        )

    except ValueError:
        return "Ingreso no encontrado", 404

    if es_recurrente:
        flash(
            "El ingreso seleccionado y los futuros registros de la repetición se eliminaron correctamente.",
            "success"
        )
    else:
        flash(
            "El ingreso se eliminó correctamente.",
            "success"
        )

    return redirect(
        url_for(
            "detalle.ingresos",
            mes=request.args.get("mes", type=int),
            año=request.args.get("año", type=int)
        )
    )
    
    