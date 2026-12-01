"""CONTROLADOR: lógica de autenticación (login, recuperar y restablecer contraseña).

Igual que en clientes, cada función devuelve una tupla (datos, código_http).
"""
import re
from functools import wraps

import jwt
from flask import current_app, g, jsonify, request

from database import db
from models.usuario import Usuario
from services import jwt_service
from services.correo_service import enviar_correo_recuperacion

CORREO_REGEX = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
MENSAJE_RECUPERAR = "Si el correo está registrado, te enviamos un enlace para restablecer la contraseña."


def validar_password_nueva(password):
    """Reglas de contraseña segura. Devuelve el mensaje de error o None si está bien."""
    if len(password) < 8:
        return "La contraseña debe tener mínimo 8 caracteres."
    if not re.search(r"[A-Za-z]", password) or not re.search(r"\d", password):
        return "La contraseña debe tener al menos una letra y un número."
    return None


def iniciar_sesion(data):
    """Valida el usuario contra la BD y, si es correcto, entrega un JWT de acceso."""
    correo = (data.get("correo") or "").strip().lower()
    password = data.get("password") or ""

    errores = {}
    if not correo:
        errores["correo"] = "El correo es obligatorio."
    elif not CORREO_REGEX.match(correo):
        errores["correo"] = "Ingresa un correo válido."
    if not password:
        errores["password"] = "La contraseña es obligatoria."
    if errores:
        return {"mensaje": "Datos inválidos.", "errores": errores}, 400

    usuario = Usuario.query.filter_by(correo=correo).first()
    # Mismo mensaje si el correo no existe o si la contraseña está mal: así no se revela qué correos existen.
    if not usuario or not usuario.check_password(password):
        return {"mensaje": "Correo o contraseña incorrectos."}, 401
    if not usuario.activo:
        return {"mensaje": "Tu usuario está inactivo. Contacta al administrador."}, 403

    return {"token": jwt_service.crear_token_acceso(usuario), "usuario": usuario.to_dict()}, 200


def solicitar_recuperacion(data):
    """Genera un JWT de recuperación y lo envía al correo del usuario."""
    correo = (data.get("correo") or "").strip().lower()
    if not correo or not CORREO_REGEX.match(correo):
        return {"mensaje": "Datos inválidos.", "errores": {"correo": "Ingresa un correo válido."}}, 400

    usuario = Usuario.query.filter_by(correo=correo).first()
    if usuario and usuario.activo:
        token = jwt_service.crear_token_recuperacion(usuario)
        enlace = f"{current_app.config['FRONTEND_URL']}/restablecer-contrasena?token={token}"
        try:
            enviar_correo_recuperacion(usuario, enlace)
        except Exception as e:  # noqa: BLE001 - se registra y se avisa sin exponer detalles
            current_app.logger.error("No se pudo enviar el correo de recuperación: %s", e)
            return {"mensaje": "No se pudo enviar el correo. Intenta más tarde."}, 500

    # Respuesta igual exista o no el correo (seguridad).
    return {"mensaje": MENSAJE_RECUPERAR}, 200


def restablecer_password(data):
    """Verifica el JWT del enlace y guarda la nueva contraseña encriptada."""
    token = data.get("token") or ""
    password = data.get("password") or ""
    confirmar = data.get("confirmar") or ""

    try:
        datos = jwt_service.decodificar_token(token, "recuperacion")
    except jwt.ExpiredSignatureError:
        return {"mensaje": "El enlace venció. Solicita uno nuevo."}, 400
    except jwt.InvalidTokenError:
        return {"mensaje": "El enlace no es válido."}, 400

    usuario = db.session.get(Usuario, int(datos["sub"]))
    if not usuario or not jwt_service.huella_coincide(usuario, datos):
        return {"mensaje": "Este enlace ya fue usado o no es válido. Solicita uno nuevo."}, 400

    errores = {}
    error_pwd = validar_password_nueva(password)
    if error_pwd:
        errores["password"] = error_pwd
    if password != confirmar:
        errores["confirmar"] = "Las contraseñas no coinciden."
    if errores:
        return {"mensaje": "Datos inválidos.", "errores": errores}, 400

    usuario.set_password(password)
    db.session.commit()
    return {"mensaje": "Contraseña actualizada. Ya puedes iniciar sesión."}, 200


def perfil_actual():
    """Devuelve el usuario dueño del token (lo deja `token_requerido` en g.usuario)."""
    return g.usuario.to_dict(), 200


def token_requerido(funcion):
    """Decorador: protege una ruta. Exige el header  Authorization: Bearer <token>."""

    @wraps(funcion)
    def envoltura(*args, **kwargs):
        if request.method == "OPTIONS":  # preflight de CORS
            return funcion(*args, **kwargs)

        encabezado = request.headers.get("Authorization", "")
        if not encabezado.startswith("Bearer "):
            return jsonify({"mensaje": "Debes iniciar sesión."}), 401
        try:
            datos = jwt_service.decodificar_token(encabezado[7:], "acceso")
        except jwt.ExpiredSignatureError:
            return jsonify({"mensaje": "Tu sesión venció. Inicia sesión de nuevo."}), 401
        except jwt.InvalidTokenError:
            return jsonify({"mensaje": "Sesión no válida."}), 401

        usuario = db.session.get(Usuario, int(datos["sub"]))
        if not usuario or not usuario.activo:
            return jsonify({"mensaje": "Sesión no válida."}), 401

        g.usuario = usuario
        return funcion(*args, **kwargs)

    return envoltura