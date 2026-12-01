"""RUTAS: endpoints de autenticación. Solo reciben la petición y llaman al controlador.

| Método | URL                       | Acción                                     |
|--------|---------------------------|--------------------------------------------|
| POST   | /api/auth/login           | Iniciar sesión (devuelve JWT)              |
| POST   | /api/auth/recuperar       | Enviar enlace de recuperación al correo    |
| POST   | /api/auth/restablecer     | Cambiar la contraseña con el token del correo |
| GET    | /api/auth/perfil          | Datos del usuario logueado (requiere JWT)  |
"""
from flask import Blueprint, jsonify, request

from controllers import auth_controller as controller

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.post("/login")
def login():
    datos, codigo = controller.iniciar_sesion(request.get_json(silent=True) or {})
    return jsonify(datos), codigo


@auth_bp.post("/recuperar")
def recuperar():
    datos, codigo = controller.solicitar_recuperacion(request.get_json(silent=True) or {})
    return jsonify(datos), codigo


@auth_bp.post("/restablecer")
def restablecer():
    datos, codigo = controller.restablecer_password(request.get_json(silent=True) or {})
    return jsonify(datos), codigo


@auth_bp.get("/perfil")
@controller.token_requerido
def perfil():
    datos, codigo = controller.perfil_actual()
    return jsonify(datos), codigo