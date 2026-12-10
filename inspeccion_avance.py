from pathlib import Path
import re
import app as app_mod

p_app = Path("app.py")
txt = p_app.read_text(encoding="utf-8")

m_wa = re.search(r"ADMIN_WHATSAPP_NUMERO\s*=\s*[^\n]+", txt)
print("ADMIN_WHATSAPP_NUMERO:", m_wa.group(0) if m_wa else "No encontrado")

tpl_wa = Path("templates/fm_recordatorios_whatsapp.html")
print("Existe fm_recordatorios_whatsapp.html:", tpl_wa.exists())
if tpl_wa.exists():
    print("--- fm_recordatorios_whatsapp.html ---")
    print(tpl_wa.read_text(encoding="utf-8"))

with app_mod.app.app_context():
    print("Columnas OrdenTrabajo:", [c.name for c in app_mod.OrdenTrabajo.__table__.columns])
    print("Columnas Usuario:", [c.name for c in app_mod.Usuario.__table__.columns])
    for u in app_mod.Usuario.query.all():
        info = {c.name: getattr(u, c.name) for c in app_mod.Usuario.__table__.columns if c.name not in ("password", "password_hash", "clave")}
        print("Usuario:", info)
