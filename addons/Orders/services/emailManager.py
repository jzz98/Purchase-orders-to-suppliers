import smtplib
from dotenv import load_dotenv
from os import getenv
from email.message import EmailMessage

load_dotenv()

SMTP_HOST = "smtp.gmail.com"
SMTP_PORT = getenv('SMTP_PORT')
SMTP_USER = getenv('SMTP_USER')
SMTP_PASSWORD = getenv('SMTP_PASSWORD')
SMTP_FROM = SMTP_USER


def get_email_config():
    return {
        "host": SMTP_HOST,
        "port": SMTP_PORT,
        "user": SMTP_USER,
        "password": SMTP_PASSWORD,
        "sender": SMTP_FROM,
    }


def send_message(msg):
    config = get_email_config()
    with smtplib.SMTP_SSL(config["host"], config["port"]) as smtp:
        smtp.login(config["user"], config["password"])
        smtp.send_message(msg)


def send_email(to):
    try:
        msg = EmailMessage()
        msg['Subject'] = "Registro completado"
        msg['From'] = SMTP_FROM
        msg['To'] = to

        # Texto plano (fallback)
        msg.set_content(
            "Tu cuenta ha sido creada correctamente en Boxes. "
            "Si no reconoces esta acción, puedes ignorar este mensaje."
        )

        html = f"""
        <!DOCTYPE html>
        <html>
        <body style="font-family: Arial, sans-serif; background-color: #f4f4f4; padding: 20px;">
            <div style="max-width: 500px; margin: auto; background: white; padding: 25px; border-radius: 12px; text-align: center;">
                
                <h2 style="color: #2c3e50;">Registro exitoso 🎉</h2>
                
                <p style="color: #555; font-size: 15px;">
                    Tu cuenta ha sido creada correctamente en <strong>Boxes</strong>.
                </p>

                <p style="color: #666; font-size: 14px;">
                    Ya puedes comenzar a utilizar nuestros servicios y explorar todo lo que tenemos preparado para ti.
                </p>

                <hr style="margin: 25px 0; border: none; border-top: 1px solid #eee;">

                <p style="font-size: 13px; color: #999;">
                    Si no realizaste este registro, puedes ignorar este mensaje sin inconvenientes.
                </p>

                <p style="font-size: 12px; color: #bbb; margin-top: 20px;">
                    © 2026 Boxes. Todos los derechos reservados.
                </p>
            </div>
        </body>
        </html>
        """

        msg.add_alternative(html, subtype='html')

        send_message(msg)

        return True

    except Exception as exp:
        print(exp)
        raise Exception(exp)