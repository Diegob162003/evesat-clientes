"""SERVICIO JWT: crea y verifica los tokens.

Se usan dos tipos de token, los dos firmados con JWT_SECRET:
- "acceso":      se entrega al iniciar sesión y se envía en cada petición protegida.
- "recuperacion": va dentro del enlace que llega al correo para cambiar la contraseña.
"""
import hashlib
from datetime import datetime, timedelta, timezone

import jwt
from flask import current_app


def _ahora():
    return datetime.now(timezone.utc)


def _huella_password(usuario):
    """Pequeña "huella" del hash actual de la contraseña.

    Se mete en el token de recuperación: cuando la contraseña cambia, la huella cambia
    y el enlace del correo deja de servir (así solo se puede usar una vez).
    """
    return hashlib.sha256(usuario.password_hash.encode()).hexdigest()[:16]


def crear_token_acceso(usuario):
    datos = {
        "sub": str(usuario.id),
        "tipo": "acceso",
        "rol": usuario.rol,
        "iat": _ahora(),
        "exp": _ahora() + timedelta(hours=current_app.config["JWT_EXPIRA_HORAS"]),
    }
    return jwt.encode(datos, current_app.config["JWT_SECRET"], algorithm="HS256")


def crear_token_recuperacion(usuario):
    datos = {
        "sub": str(usuario.id),
        "tipo": "recuperacion",
        "pwd": _huella_password(usuario),
        "iat": _ahora(),
        "exp": _ahora() + timedelta(minutes=current_app.config["JWT_RECUPERACION_MINUTOS"]),
    }
    return jwt.encode(datos, current_app.config["JWT_SECRET"], algorithm="HS256")


def decodificar_token(token, tipo_esperado):
    """Verifica firma, vencimiento y tipo. Devuelve los datos o lanza jwt.InvalidTokenError."""
    datos = jwt.decode(token, current_app.config["JWT_SECRET"], algorithms=["HS256"])
    if datos.get("tipo") != tipo_esperado:
        raise jwt.InvalidTokenError("Tipo de token incorrecto.")
    return datos


def huella_coincide(usuario, datos_token):
    return datos_token.get("pwd") == _huella_password(usuario)