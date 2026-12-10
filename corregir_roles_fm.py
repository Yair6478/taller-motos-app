from pathlib import Path

p = Path("app.py")
txt = p.read_text(encoding="utf-8")

viejo_mr = """    if getattr(current_user, "rol", None) not in ("administrador", "recepcionista", "mecanicos", "mecanico"):
        abort(403)"""

nuevo_mr = """    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador", "recepcionista", "mecanicos", "mecanico"):
        abort(403)"""

viejo_wa = """    if getattr(current_user, "rol", None) not in ("administrador", "recepcionista"):
        abort(403)"""

nuevo_wa = """    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador", "recepcionista"):
        abort(403)"""

cambios = 0
if viejo_mr in txt:
    txt = txt.replace(viejo_mr, nuevo_mr, 1)
    cambios += 1
if viejo_wa in txt:
    txt = txt.replace(viejo_wa, nuevo_wa, 1)
    cambios += 1

if cambios == 0:
    raise SystemExit("No se encontraron los bloques de validacion de rol esperados en app.py")

p.write_text(txt, encoding="utf-8")
print(f"Actualizados {cambios} bloques de roles en app.py")
