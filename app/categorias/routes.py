from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user

from .forms import CategoriaForm
from servicios.servicio_categoria import ServicioCategoria


categorias = Blueprint(
    "categorias",
    __name__,
    template_folder="templates"
)

@categorias.route("/categorias/nueva", methods=["GET", "POST"])
@login_required
def nueva():
    form = CategoriaForm()
    if form.validate_on_submit():
        servicio = ServicioCategoria()
        datos = {
            "nombre": form.nombre.data.strip(),
            "tipo": form.tipo.data,
            "usuario_id": current_user.id_usuario,
            "activa": True
        }
        try:
            servicio.crear(datos)
            flash("Categoría creada correctamente.", "success")
            return redirect(url_for("categorias.listar"))
        except ValueError as error:
            flash(str(error), "danger")
    return render_template(
        "categorias/nueva.html",
        form=form
    )

@categorias.route("/categorias")
@login_required
def listar():
    servicio = ServicioCategoria()
    lista_categorias = servicio.listar_por_usuario(
        current_user.id_usuario
    )
    return render_template(
        "categorias/listar.html",
        categorias=lista_categorias
    )
    
@categorias.route(
    "/categorias/<int:id_categoria>/desactivar",
    methods=["POST"]
)
@login_required
def desactivar(id_categoria):

    servicio = ServicioCategoria()

    try:
        servicio.desactivar(
            id_categoria,
            current_user.id_usuario
        )
    except ValueError:
        return "Categoría no encontrada", 404

    return redirect(url_for("categorias.listar"))


@categorias.route(
    "/categorias/<int:id_categoria>/reactivar",
    methods=["POST"]
)
@login_required
def reactivar(id_categoria):

    servicio = ServicioCategoria()

    try:
        servicio.reactivar(
            id_categoria,
            current_user.id_usuario
        )
    except ValueError:
        return "Categoría no encontrada", 404

    return redirect(url_for("categorias.listar"))    