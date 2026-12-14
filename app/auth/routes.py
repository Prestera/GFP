import secrets
from datetime import datetime, timedelta, timezone

from flask import (Blueprint, render_template, redirect, url_for, flash, session)
from flask_login import login_user, logout_user
from .forms import (LoginForm, RegistroForm, RecuperarForm, NuevaPasswordForm)
from models import db
from models.usuario import Usuario
from servicios.servicio_email import ServicioEmail

auth = Blueprint(
    "auth",
    __name__,
    template_folder="templates"
)

@auth.route(
    "/login",
    methods=["GET", "POST"]
)
def login():
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(
            username=form.username.data
        ).first()

        if usuario and usuario.verificar_password(
            form.password.data
        ):
            login_user(usuario)

            return redirect(
                url_for("dashboard.inicio")
            )

        flash(
            "Los datos ingresados son incorrectos.",
            "danger"
        )

    return render_template(
        "auth/login.html",
        form=form
    )

@auth.route(
    "/registro",
    methods=["GET", "POST"]
)
def registro():
    form = RegistroForm()
    if form.validate_on_submit():
        usuario_existente = Usuario.query.filter_by(
            username=form.username.data.strip()
        ).first()

        if usuario_existente:
            flash(
                "El nombre de usuario ya existe.",
                "danger"
            )

            return render_template(
                "auth/registro.html",
                form=form
            )

        email = form.email.data.strip().lower()
        email_existente = Usuario.query.filter_by(
            email=email
        ).first()

        if email_existente:
            flash(
                "El correo electrónico ya está registrado.",
                "danger"
            )

            return render_template(
                "auth/registro.html",
                form=form
            )

        usuario = Usuario(
            nombre=form.nombre.data.strip(),
            username=form.username.data.strip(),
            email=email
        )

        usuario.establecer_password(
            form.password.data
        )

        db.session.add(usuario)
        db.session.commit()

        flash(
            "Usuario registrado correctamente.",
            "success"
        )

        return redirect(
            url_for("auth.login")
        )

    return render_template(
        "auth/registro.html",
        form=form
    )


@auth.route(
    "/recuperar",
    methods=["GET", "POST"]
)
def recuperar():

    # ETAPA 3: cambiar la contraseña después
    # de verificar correctamente el código.

    if "usuario_recuperar_id" in session:

        ahora = datetime.now(timezone.utc).timestamp()

        if ahora >= session.get(
            "recuperacion_verificada_hasta",
            0
        ):
            session.pop("usuario_recuperar_id", None)
            session.pop("recuperacion_verificada_hasta", None)

            flash(
                "La autorización para cambiar la contraseña venció. Solicitá un nuevo código.",
                "warning"
            )

            return redirect(
                url_for("auth.recuperar")
            )

        form = NuevaPasswordForm()

        if form.validate_on_submit():

            usuario = db.session.get(
                Usuario,
                session["usuario_recuperar_id"]
            )

            if usuario:

                usuario.establecer_password(
                    form.password.data
                )

                usuario.limpiar_codigo_recuperacion()

                db.session.commit()

                session.pop("usuario_recuperar_id", None)
                session.pop("recuperacion_verificada_hasta", None)
                session.pop("recuperacion_usuario_id", None)
                session.pop("codigo_enviado", None)

                flash(
                    "Contraseña actualizada correctamente.",
                    "success"
                )

                return redirect(
                    url_for("auth.login")
                )

            session.pop("usuario_recuperar_id", None)
            session.pop("recuperacion_verificada_hasta", None)

            flash(
                "No se encontró el usuario.",
                "danger"
            )

            return redirect(
                url_for("auth.recuperar")
            )

        return render_template(
            "auth/nueva_password.html",
            form=form
        )

    form = RecuperarForm()

    # Recuperar automáticamente el nombre de usuario
    # durante la etapa de verificación del código.

    if session.get("codigo_enviado"):
        usuario = db.session.get(
            Usuario,
            session.get("recuperacion_usuario_id")
        )

        if usuario:
            form.username.data = usuario.username

    if form.validate_on_submit():
        #enviar código por email.
        if not session.get("codigo_enviado"):
            session.pop("recuperacion_usuario_id", None)
            session.pop("codigo_enviado", None)

            usuario = Usuario.query.filter_by(
                username=form.username.data.strip()
            ).first()

            if not usuario or not usuario.email:
                flash(
                    "No se pudo procesar la solicitud de recuperación.",
                    "danger"
                )
                return render_template(
                    "auth/recuperar.html",
                    form=form,
                    codigo_enviado=False
                )
            # Generar código aleatorio de seis dígitos.
            codigo = f"{secrets.randbelow(1000000):06d}"

            usuario.establecer_codigo_recuperacion(
                codigo,
                minutos=5
            )

            db.session.commit()
            try:
                servicio_email = ServicioEmail()
                servicio_email.enviar_codigo(
                    usuario.email,
                    codigo,
                    usuario.nombre
                )
                session["recuperacion_usuario_id"] = usuario.id_usuario
                session["codigo_enviado"] = True

                flash(
                    "Si la solicitud pudo procesarse, recibirás un código en tu correo electrónico.",
                    "success"
                )

                return redirect(
                    url_for("auth.recuperar")
                )

            except Exception:
                usuario.limpiar_codigo_recuperacion()
                db.session.commit()
                session.pop("recuperacion_usuario_id", None)
                session.pop("codigo_enviado", None)

                flash(
                    "No fue posible enviar el correo. Intentá nuevamente más tarde.",
                    "danger"
                )

                return render_template(
                    "auth/recuperar.html",
                    form=form,
                    codigo_enviado=False
                )


        # ETAPA 2: verificar el código recibido.

        usuario = db.session.get(
            Usuario,
            session.get("recuperacion_usuario_id")
        )

        if (
            usuario
            and usuario.verificar_codigo_recuperacion(
                form.codigo_recuperacion.data
            )
        ):

            db.session.commit()

            session.pop(
                "recuperacion_usuario_id",
                None
            )

            session.pop(
                "codigo_enviado",
                None
            )

            session["usuario_recuperar_id"] = usuario.id_usuario

            # La autorización para cambiar la contraseña
            # tiene una validez de diez minutos.

            session["recuperacion_verificada_hasta"] = (
                datetime.now(timezone.utc)
                + timedelta(minutes=10)
            ).timestamp()

            return redirect(
                url_for("auth.recuperar")
            )


        if usuario:
            db.session.commit()

        flash(
            "El código es incorrecto, venció o superaste los intentos permitidos.",
            "danger"
        )


    # Mostrar el formulario con el estado actual.

    return render_template(
        "auth/recuperar.html",
        form=form,
        codigo_enviado=session.get("codigo_enviado", False)
    )


# CANCELAR RECUPERACIÓN Y CAMBIAR USUARIO

@auth.route(
    "/recuperar/cambiar-usuario",
    methods=["POST"]
)
def cambiar_usuario():
    usuario_id = session.get("recuperacion_usuario_id")
    if usuario_id:
        usuario = db.session.get(
            Usuario,
            usuario_id
        )
        if usuario:
            # Invalidar el código anterior.
            usuario.limpiar_codigo_recuperacion()
            db.session.commit()

    # Limpiar los datos de la recuperación actual.

    session.pop("recuperacion_usuario_id", None)
    session.pop("codigo_enviado", None)

    flash(
        "Podés ingresar nuevamente tu nombre de usuario.",
        "info"
    )
    return redirect(
        url_for("auth.recuperar")
    )


@auth.route("/logout", methods=["POST"])
def logout():
    logout_user()
    flash(
        "Sesión cerrada correctamente.",
        "success"
    )
    return redirect(
        url_for("auth.login")
    )
