from pathlib import Path
import re

app_txt = Path("app.py").read_text(encoding="utf-8")
m_route = re.search(r"def admin_panel\(.*?\n(.*?)(?=\n@app\.route|\ndef |\Z)", app_txt, re.S)
if m_route:
    templates_usados = re.findall(r"render_template\([\x27\"]([^\x27\"]+)[\x27\"]", m_route.group(1))
    print("Plantilla en admin_panel():", templates_usados)

p = Path("templates/admin_panel.html")
txt = p.read_text(encoding="utf-8")

idx = txt.find("TARJETAS DEL DASHBOARD")
if idx != -1:
    print("--- Tramo TARJETAS DEL DASHBOARD ---")
    print(txt[idx:idx + 3600])
