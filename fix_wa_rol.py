from pathlib import Path
import re

p = Path("app.py")
txt = p.read_text(encoding="utf-8")

patron = re.compile(
    r'    if getattr\(current_user, "rol", None\) not in \(\s*"administrador",\s*"recepcionista"\s*\):\s*\n\s*abort\(403\)'
)

reemplazo = (
    '    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()\n'
    '    if rol_actual not in ("admin", "administrador", "recepcionista"):\n'
    '        abort(403)'
)

nuevo_txt, n = patron.subn(reemplazo, txt, count=1)
if n == 0:
    raise SystemExit("No se encontro el bloque de rol de fm_recordatorios_whatsapp")

p.write_text(nuevo_txt, encoding="utf-8")
print("Actualizado fm_recordatorios_whatsapp en app.py")
