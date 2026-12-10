from pathlib import Path
import re

app_txt = Path("app.py").read_text(encoding="utf-8")
m_dias = re.search(r"DIAS_MOTO_REPRESADA\s*=\s*[^\n]+", app_txt)
print("DIAS_MOTO_REPRESADA:", m_dias.group(0) if m_dias else "No encontrado")

tpl_path = Path("templates/fm_motos_represadas.html")
print("Existe plantilla:", tpl_path.exists())
if tpl_path.exists():
    print("--- Contenido fm_motos_represadas.html ---")
    print(tpl_path.read_text(encoding="utf-8")[:2500])
