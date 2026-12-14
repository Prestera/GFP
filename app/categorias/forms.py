from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length


class CategoriaForm(FlaskForm):
    nombre = StringField(
        "Nombre",
        validators=[
            DataRequired(message="El nombre es obligatorio"),
            Length(
                max=25,
                message="El nombre no puede superar los 25 caracteres"
            )
        ]
    )
    tipo = SelectField(
        "Tipo",
        choices=[
            ("gasto", "Gasto"),
            ("ingreso", "Ingreso")
        ],
        validators=[DataRequired()]
    )
    submit = SubmitField("Guardar categoría")