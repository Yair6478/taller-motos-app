from pathlib import Path
import re

p = Path("app.py")
txt = p.read_text(encoding="utf-8")

txt_dias, n_dias = re.subn(
    r"^(DIAS_MOTO_REPRESADA\s*=\s*)\d+",
    r"\g<1>30",
    txt,
    count=1,
    flags=re.M,
)
if n_dias == 0:
    raise SystemExit("No se encontro DIAS_MOTO_REPRESADA en app.py")

if "campo_fecha <= limite" not in txt_dias:
    raise SystemExit("No se encontro 'campo_fecha <= limite' en app.py")

txt_final = txt_dias.replace("campo_fecha <= limite", "campo_fecha < limite", 1)
p.write_text(txt_final, encoding="utf-8")
print("Actualizado app.py: DIAS_MOTO_REPRESADA = 30 y 'campo_fecha < limite'")

tpl = Path("templates/fm_motos_represadas.html")
if tpl.exists():
    t_txt = tpl.read_text(encoding="utf-8")
    t_nuevo = t_txt.replace("({{ dias_limite }}+ dias)", "(mas de {{ dias_limite }} dias)")
    if t_nuevo != t_txt:
        tpl.write_text(t_nuevo, encoding="utf-8")
        print("Actualizada plantilla fm_motos_represadas.html")
