"""Configuración de la aplicación: lee las variables del archivo .env."""
import os

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Si no hay DATABASE_URL, se usa SQLite (un archivo local) para no bloquear las pruebas.
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL") or (
        "sqlite:///" + os.path.join(BASE_DIR, "evesat.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # Evita errores "MySQL server has gone away" en hostings que cierran conexiones inactivas.
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True, "pool_recycle": 280}

    CORS_ORIGINS = [
        o.strip()
        for o in os.getenv("CORS_ORIGINS", "*").split(",")
        if o.strip()
    ]

    # Para que los JSON muestren tildes y ñ tal cual.
    JSON_AS_ASCII = False
    
    
    # ---------- Autenticación (JWT) ----------
    # Clave con la que se firman los tokens. En producción pon una larga y aleatoria en el .env.
    JWT_SECRET = os.getenv("JWT_SECRET") or "clave-de-desarrollo-cambiala-en-el-archivo-env-2026"
    JWT_EXPIRA_HORAS = int(os.getenv("JWT_EXPIRA_HORAS", "8"))
    JWT_RECUPERACION_MINUTOS = int(os.getenv("JWT_RECUPERACION_MINUTOS", "15"))

    # URL del frontend: se usa para armar el enlace que llega al correo.
    FRONTEND_URL = (os.getenv("FRONTEND_URL") or "http://localhost:8080").rstrip("/")

    # ---------- Correo ----------
    # En Render gratis usa BREVO_API_KEY (Render bloquea SMTP). En local puedes usar SMTP.
    RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
    RESEND_FROM = os.getenv("RESEND_FROM") or "EVESAT <onboarding@resend.dev>"
    BREVO_API_KEY = os.getenv("BREVO_API_KEY", "")
    MAIL_SERVER = os.getenv("MAIL_SERVER", "")
    MAIL_PORT = int(os.getenv("MAIL_PORT", "587"))
    MAIL_USERNAME = os.getenv("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.getenv("MAIL_PASSWORD", "")
    MAIL_FROM = os.getenv("MAIL_FROM", "")

    # Usuario administrador que se crea solo la primera vez (si la tabla usuarios está vacía).
    ADMIN_NOMBRE = os.getenv("ADMIN_NOMBRE", "Diego Buitrago")
    ADMIN_CORREO = os.getenv("ADMIN_CORREO", "admin@evesat.com")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "Evesat2026")
