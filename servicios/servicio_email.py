import os
import smtplib
from email.message import EmailMessage


class ServicioEmail:
    def __init__(self):
        self.email = os.getenv("GMAIL_EMAIL")
        self.password = os.getenv("GMAIL_APP_PASSWORD")

        if not self.email or not self.password:
            raise ValueError(
                "Faltan configurar las credenciales de Gmail."
            )

    def enviar_codigo(self, destinatario, codigo, nombre_usuario):
        mensaje = EmailMessage()

        mensaje["Subject"] = "Recuperación de contraseña - Gestión Financiera"
        mensaje["From"] = self.email
        mensaje["To"] = destinatario

        mensaje.set_content(
            f"""
Hola, {nombre_usuario}

Recibimos una solicitud para recuperar tu contraseña
de Gestión Financiera.
Tu código de recuperación es: {codigo}
Este código tiene una validez de 5 minutos.
Si no solicitaste este cambio, podés ignorar este correo.

Saludos,
Gestión Financiera.
"""
        )

        try:
            with smtplib.SMTP("smtp.gmail.com", 587) as servidor:
                servidor.starttls()
                servidor.login(self.email, self.password)
                servidor.send_message(mensaje)
            return True
        except Exception as error:
            raise RuntimeError(
                f"No se pudo enviar el correo: {error}"
            )
