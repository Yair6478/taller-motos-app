from pathlib import Path
import py_compile

py_compile.compile("app.py", doraise=True)
print("Sintaxis de app.py verificada sin errores.")

for name in ["admin_panel.html", "panel_recepcionista.html"]:
    p = Path("templates") / name
    if p.exists():
        html = p.read_text(encoding="utf-8")
        barra = '''
<!-- === ACCESOS DIRECTOS FAMILIA MOTERA === -->
<div class="d-flex flex-wrap gap-2 my-3" id="fm-accesos-rapidos">
  <a href="{{ url_for('fm_motos_represadas') }}" class="btn btn-danger">Motos Represadas</a>
  <a href="{{ url_for('fm_recordatorios_whatsapp') }}" class="btn btn-success">Recordatorios WhatsApp</a>
</div>
'''
        if "id=\"fm-accesos-rapidos\"" not in html:
            p.write_text(barra + "\n" + html, encoding="utf-8")
            print(f"Accesos rapidos agregados en {p}")
