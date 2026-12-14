from models import db
from datetime import date
from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from models.gasto import Gasto
from models.ingreso import Ingreso
from models.categoria import Categoria
from servicios.servicio_financiero import ServicioFinanciero
from ..gastos.forms import GastoForm
from ..ingresos.forms import IngresoForm


detalle = Blueprint(
    "detalle",
    __name__,
    template_folder="templates"
)


@detalle.route("/detalle/ingresos")
@login_required
def ingresos():
    fecha_actual = date.today()
    servicio = ServicioFinanciero()

    mes = request.args.get("mes", fecha_actual.month, type=int)
    año = request.args.get("año", fecha_actual.year, type=int)

    if mes < 1 or mes > 12 or año < 2025:
        mes = fecha_actual.month
        año = fecha_actual.year

    # Obtener ingresos del usuario
    todos_los_ingresos = Ingreso.query.filter_by(
        usuario_id=current_user.id_usuario
    ).all()

    # Filtrar ingresos del período seleccionado
    ingresos_del_mes = [
        ingreso for ingreso in todos_los_ingresos
        if ingreso.fecha.year == año and ingreso.fecha.month == mes
    ]

    # Obtener totales agrupados por categoría
    ingresos_por_categoria = servicio.ingresos_por_mes(
        current_user.id_usuario,
        año,
        mes
    )
    
    comparacion_ingresos = servicio.comparar_ingresos_mes_anterior(
        current_user.id_usuario,
        año,
        mes
    )
    
    comparacion_ingresos = {
        item["categoria"]: item
        for item in comparacion_ingresos
    }
    
    

    total_ingresos = sum(ingresos_por_categoria.values())

    # Preparar formulario para el modal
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

    return render_template(
        "detalle/detalle_ingreso.html",
        ingresos=ingresos_del_mes,
        ingresos_por_categoria=ingresos_por_categoria,
        total_ingresos=total_ingresos,
        comparacion_ingresos=comparacion_ingresos,
        mes=mes,
        año=año,
        form=form,
        date=date
    )


@detalle.route("/detalle/gastos")
@login_required
def gastos():
    fecha_actual = date.today()
    servicio = ServicioFinanciero()

    mes = request.args.get("mes", fecha_actual.month, type=int)
    año = request.args.get("año", fecha_actual.year, type=int)

    if mes < 1 or mes > 12 or año < 2025:
        mes = fecha_actual.month
        año = fecha_actual.year

    # Obtener gastos del usuario
    todos_los_gastos = Gasto.query.filter_by(
        usuario_id=current_user.id_usuario
    ).all()

    # Filtrar gastos del período seleccionado
    gastos_del_mes = [
        gasto for gasto in todos_los_gastos
        if gasto.fecha.year == año and gasto.fecha.month == mes
    ]

    # Obtener totales agrupados por categoría
    gastos_por_categoria = servicio.gastos_por_mes(
        current_user.id_usuario,
        año,
        mes
    )

    comparacion_gastos = servicio.comparar_gastos_mes_anterior(
            current_user.id_usuario,
            año,
            mes
        )
    
    # Convertir la comparación en un diccionario
    comparacion_gastos = {
        item["categoria"]: item
        for item in comparacion_gastos
    }
    
    total_gastos = sum(gastos_por_categoria.values())
    
    # Preparar formulario para el modal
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
    
    

    return render_template(
        "detalle/detalle_gasto.html",
        gastos=gastos_del_mes,
        gastos_por_categoria=gastos_por_categoria,
        total_gastos=total_gastos,
        comparacion_gastos=comparacion_gastos,
        mes=mes,
        año=año,
        form=form,
        date=date
    )
