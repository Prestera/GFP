import os

from flask import Flask

from app.extensions import login_manager, csrf

from app.auth.routes import auth
from app.gastos.routes import gastos
from app.ingresos.routes import ingresos
from app.resumen.routes import resumen
from app.dashboard.routes import dashboard
from app.detalle.routes import detalle
from app.categorias.routes import categorias
from app.exportaciones.routes import exportaciones

from models import db
from models.categoria import Categoria
from models.gasto import Gasto
from models.ingreso import Ingreso
from models.usuario import Usuario

from sqlalchemy import inspect


def formato_argentino(valor):

    valor = f"{valor:,.2f}"
    valor = valor.replace(",", "X").replace(".", ",").replace("X", ".")

    return valor

MESES = [
    "Enero", "Febrero", "Marzo", "Abril",
    "Mayo", "Junio", "Julio", "Agosto",
    "Septiembre", "Octubre", "Noviembre", "Diciembre"
]

def nombre_mes(numero_mes):
    if 1 <= numero_mes <= 12:
        return MESES[numero_mes - 1]
    return ""


def actualizar_base_datos():

    inspector = inspect(db.engine)

    columnas_gastos = [
        columna["name"]
        for columna in inspector.get_columns("gastos")
    ]

    columnas_ingresos = [
        columna["name"]
        for columna in inspector.get_columns("ingresos")
    ]

    if "id_repeticion" not in columnas_gastos:
        db.session.execute(
            db.text(
                "ALTER TABLE gastos ADD COLUMN id_repeticion VARCHAR(36)"
            )
        )

    if "id_repeticion" not in columnas_ingresos:
        db.session.execute(
            db.text(
                "ALTER TABLE ingresos ADD COLUMN id_repeticion VARCHAR(36)"
            )
        )

    db.session.commit()


def crear_app():

    app = Flask(__name__)

    app.jinja_env.filters["argentino"] = formato_argentino
    app.jinja_env.filters["nombre_mes"] = nombre_mes
    # CONFIGURACIÓN

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///gestion_financiera.db"

    secret_key = os.getenv("SECRET_KEY")

    if not secret_key:
        raise RuntimeError(
            "No se encontró la variable de entorno SECRET_KEY."
        )

    app.config["SECRET_KEY"] = secret_key

    # INICIALIZACIÓN DE EXTENSIONES

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    login_manager.login_view = "auth.login"

    # REGISTRO DE BLUEPRINTS

    app.register_blueprint(auth)
    app.register_blueprint(gastos)
    app.register_blueprint(ingresos)
    app.register_blueprint(resumen)
    app.register_blueprint(dashboard)
    app.register_blueprint(detalle)
    app.register_blueprint(categorias)
    app.register_blueprint(exportaciones)

    # CREACIÓN Y ACTUALIZACIÓN DE TABLAS

    with app.app_context():

        db.create_all()

        actualizar_base_datos()

    return app


@login_manager.user_loader
def cargar_usuario(id_usuario):

    return Usuario.query.get(int(id_usuario))