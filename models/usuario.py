from datetime import datetime, timedelta, timezone
from models import db
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


class Usuario(db.Model, UserMixin):
    __tablename__ = "usuarios"

    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)

    # Datos para recuperación de contraseña
    email = db.Column(db.String(120), unique=True, nullable=False)
    codigo_recuperacion_hash = db.Column(db.String(255), nullable=True)
    codigo_recuperacion_expira = db.Column(db.DateTime, nullable=True)
    intentos_recuperacion = db.Column(db.Integer, default=0, nullable=False)
    
    # Flask-Login
    def get_id(self):
        return str(self.id_usuario)

    # Gestión de contraseña
    def establecer_password(self, password):
        self.password = generate_password_hash(password)

    def verificar_password(self, password):
        return check_password_hash(self.password, password)

    # Gestión del código de recuperación
    def establecer_codigo_recuperacion(self, codigo, minutos=5):
        ahora = datetime.now(timezone.utc).replace(tzinfo=None)

        self.codigo_recuperacion_hash = generate_password_hash(codigo)
        self.codigo_recuperacion_expira = ahora + timedelta(minutes=minutos)
        self.intentos_recuperacion = 0

    def verificar_codigo_recuperacion(self, codigo):
        if not self.codigo_recuperacion_hash:
            return False

        if not self.codigo_recuperacion_expira:
            return False

        ahora = datetime.now(timezone.utc).replace(tzinfo=None)

        if ahora >= self.codigo_recuperacion_expira:
            return False

        if self.intentos_recuperacion >= 5:
            return False

        self.intentos_recuperacion += 1

        return check_password_hash(
            self.codigo_recuperacion_hash,
            codigo
        )

    def limpiar_codigo_recuperacion(self):
        self.codigo_recuperacion_hash = None
        self.codigo_recuperacion_expira = None
        self.intentos_recuperacion = 0
