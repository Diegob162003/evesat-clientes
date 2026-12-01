"""MODELO: representa la tabla `usuarios` (las personas que pueden iniciar sesión)."""
from datetime import datetime

from werkzeug.security import check_password_hash, generate_password_hash

from database import db


class Usuario(db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(120), nullable=False)
    correo = db.Column(db.String(150), nullable=False, unique=True)
    # Nunca se guarda la contraseña real: solo su hash (texto encriptado que no se puede revertir).
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(30), nullable=False, default="Administrador")
    activo = db.Column(db.Boolean, nullable=False, default=True)
    fecha_registro = db.Column(db.DateTime, nullable=False, default=datetime.now)

    def set_password(self, password):
        """Encripta la contraseña (hash scrypt con sal aleatoria) y la guarda."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Compara la contraseña escrita con el hash guardado. Devuelve True o False."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Datos públicos del usuario (sin el hash de la contraseña)."""
        return {
            "id": self.id,
            "nombre": self.nombre,
            "correo": self.correo,
            "rol": self.rol,
        }