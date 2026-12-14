
from flask_wtf import FlaskForm
from wtforms import (StringField, PasswordField, SubmitField)
from wtforms.validators import (DataRequired, Length, EqualTo, Email, Optional, Regexp)


class LoginForm(FlaskForm):
    username = StringField(
        "Usuario",
        validators=[
            DataRequired(),
            Length(max=50)
        ]
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(),
            Length(min=4, max=8)
        ]
    )

    submit = SubmitField("Ingresar")


class RegistroForm(FlaskForm):
    nombre = StringField(
        "Nombre",
        validators=[
            DataRequired(),
            Length(max=50)
        ]
    )

    username = StringField(
        "Usuario",
        validators=[
            DataRequired(),
            Length(max=50)
        ]
    )

    email = StringField(
        "Correo electrónico",
        validators=[
            DataRequired(),
            Length(max=120),
            Email(message="Ingresá un correo electrónico válido.")
        ]
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(),
            Length(min=4, max=8)
        ]
    )

    confirmar_password = PasswordField(
        "Repetir contraseña",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Las contraseñas no coinciden."
            )
        ]
    )

    submit = SubmitField("Registrarse")


class RecuperarForm(FlaskForm):
    username = StringField(
        "Usuario",
        validators=[
            DataRequired(),
            Length(max=50)
        ]
    )

    codigo_recuperacion = StringField(
        "Código de recuperación",
        validators=[
            Optional(),
            Length(min=6, max=6),
            Regexp(
                r"^[0-9]{6}$",
                message="El código debe contener exactamente 6 dígitos."
            )
        ]
    )

    submit = SubmitField("Continuar")


class NuevaPasswordForm(FlaskForm):
    password = PasswordField(
        "Nueva contraseña",
        validators=[
            DataRequired(),
            Length(min=4, max=8)
        ]
    )

    confirmar_password = PasswordField(
        "Confirmar nueva contraseña",
        validators=[
            DataRequired(),
            EqualTo(
                "password",
                message="Las contraseñas no coinciden."
            )
        ]
    )
    submit = SubmitField("Cambiar contraseña")
