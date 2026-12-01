"""SERVICIO DE CORREO: envía el enlace de recuperación de contraseña.

Hay tres formas, en este orden:
1. BREVO_API_KEY configurada -> se envía por la API HTTPS de Brevo. Es la que sirve en
   Render gratis, porque Render bloquea los puertos SMTP (25, 465, 587) en el plan free.
2. MAIL_SERVER configurado -> se envía por SMTP (ej. Gmail con contraseña de aplicación).
   Sirve en local.
3. Ninguno -> no se envía; el enlace se imprime en la consola del backend (pruebas).
No hay que instalar nada: smtplib y urllib vienen con Python.
"""
import json
import smtplib
import ssl
import urllib.request
import urllib.error
from email.message import EmailMessage
from email.utils import parseaddr

from flask import current_app


def _html_recuperacion(nombre, enlace, minutos):
    return f"""\
<div style="background:#0d0d0d;padding:32px;font-family:Arial,sans-serif;color:#e8dcc4">
  <div style="max-width:480px;margin:auto;border:1px solid #d4af6a55;border-radius:10px;padding:32px">
    <h2 style="color:#d4af6a;letter-spacing:4px;text-align:center;margin-top:0">EVESAT</h2>
    <p>Hola {nombre},</p>
    <p>Recibimos una solicitud para restablecer tu contraseña. Haz clic en el botón:</p>
    <p style="text-align:center;margin:28px 0">
      <a href="{enlace}" style="background:#d4af6a;color:#0d0d0d;padding:12px 24px;
         border-radius:4px;text-decoration:none;letter-spacing:2px;font-size:13px">
         RESTABLECER CONTRASEÑA</a>
    </p>
    <p style="font-size:12px;color:#e8dcc4aa">El enlace vence en {minutos} minutos y solo se puede usar una vez.
       Si no fuiste tú, ignora este correo: tu contraseña no cambiará.</p>
  </div>
</div>"""


def _enviar_con_brevo(cfg, destino, nombre, asunto, texto, html):
    nombre_rem, correo_rem = parseaddr(cfg["MAIL_FROM"] or cfg["MAIL_USERNAME"])
    cuerpo = {
        "sender": {"name": nombre_rem or "EVESAT", "email": correo_rem},
        "to": [{"email": destino, "name": nombre}],
        "subject": asunto,
        "textContent": texto,
        "htmlContent": html,
    }
    peticion = urllib.request.Request(
        "https://api.brevo.com/v3/smtp/email",
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={
            "api-key": cfg["BREVO_API_KEY"],
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=15) as respuesta:
            if respuesta.status >= 300:
                raise RuntimeError(f"Brevo respondió {respuesta.status}")
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Brevo respondió {e.code}: {detalle}") from e
    
def _enviar_con_resend(cfg, destino, asunto, texto, html):
    cuerpo = {
        "from": cfg["RESEND_FROM"],
        "to": [destino],
        "subject": asunto,
        "text": texto,
        "html": html,
    }
    peticion = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(cuerpo).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {cfg['RESEND_API_KEY']}",
            "Content-Type": "application/json",
            "User-Agent": "evesat-clientes/1.0",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(peticion, timeout=15) as respuesta:
            if respuesta.status >= 300:
                raise RuntimeError(f"Resend respondió {respuesta.status}")
    except urllib.error.HTTPError as e:
        detalle = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Resend respondió {e.code}: {detalle}") from e  


def enviar_correo_recuperacion(usuario, enlace):
    cfg = current_app.config
    minutos = cfg["JWT_RECUPERACION_MINUTOS"]
    asunto = "EVESAT - Recuperación de contraseña"
    texto = (
        f"Hola {usuario.nombre},\n\nPara restablecer tu contraseña abre este enlace "
        f"(vence en {minutos} minutos):\n{enlace}\n\nSi no fuiste tú, ignora este correo."
    )
    html = _html_recuperacion(usuario.nombre, enlace, minutos)
    
    if cfg["RESEND_API_KEY"]:
        _enviar_con_resend(cfg, usuario.correo, asunto, texto, html)
        return

    if cfg["BREVO_API_KEY"]:
        _enviar_con_brevo(cfg, usuario.correo, usuario.nombre, asunto, texto, html)
        return

    if not cfg["MAIL_SERVER"]:
        print(f"\n[CORREO NO CONFIGURADO] Enlace de recuperación para {usuario.correo}:\n{enlace}\n", flush=True)
        return

    msg = EmailMessage()
    msg["Subject"] = asunto
    msg["From"] = cfg["MAIL_FROM"] or cfg["MAIL_USERNAME"]
    msg["To"] = usuario.correo
    msg.set_content(texto)
    msg.add_alternative(html, subtype="html")

    contexto = ssl.create_default_context()
    if cfg["MAIL_PORT"] == 465:
        with smtplib.SMTP_SSL(cfg["MAIL_SERVER"], 465, context=contexto, timeout=15) as smtp:
            smtp.login(cfg["MAIL_USERNAME"], cfg["MAIL_PASSWORD"])
            smtp.send_message(msg)
    else:
        with smtplib.SMTP(cfg["MAIL_SERVER"], cfg["MAIL_PORT"], timeout=15) as smtp:
            smtp.starttls(context=contexto)
            smtp.login(cfg["MAIL_USERNAME"], cfg["MAIL_PASSWORD"])
            smtp.send_message(msg)