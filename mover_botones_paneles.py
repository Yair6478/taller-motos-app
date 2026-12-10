from pathlib import Path

bloque_top = """<!-- === ACCESOS DIRECTOS FAMILIA MOTERA === -->
<div class="d-flex flex-wrap gap-2 my-3" id="fm-accesos-rapidos">
  <a href="{{ url_for('fm_motos_represadas') }}" class="btn btn-danger">Motos Represadas</a>
  <a href="{{ url_for('fm_recordatorios_whatsapp') }}" class="btn btn-success">Recordatorios WhatsApp</a>
</div>"""

bloque_panel = """    <!-- === ACCESOS DIRECTOS FAMILIA MOTERA === -->
    <div class="d-flex flex-wrap gap-2 mb-4" id="fm-accesos-rapidos">
        <a href="{{ url_for('fm_motos_represadas') }}" class="btn btn-danger fw-bold shadow-sm">
            <i class="fas fa-motorcycle me-1"></i> Motos Represadas
        </a>
        <a href="{{ url_for('fm_recordatorios_whatsapp') }}" class="btn btn-success fw-bold shadow-sm">
            <i class="fab fa-whatsapp me-1"></i> Recordatorios WhatsApp
        </a>
    </div>"""

archivos = [
    (
        Path("templates/admin_panel.html"),
        "    </div>\n    </div>\n<!-- BUSCADOR GLOBAL -->",
        "    </div>\n    </div>\n\n" + bloque_panel + "\n\n<!-- BUSCADOR GLOBAL -->",
    ),
    (
        Path("templates/panel_recepcionista.html"),
        "            </div>\n        </div>\n    </div> \n\n    {% with messages",
        "            </div>\n        </div>\n    </div>\n\n" + bloque_panel + "\n\n    {% with messages",
    ),
]

for ruta, ancla, reemplazo in archivos:
    txt = ruta.read_text(encoding="utf-8")
    txt = txt.replace(bloque_top + "\n\n", "").replace(bloque_top + "\n", "").replace(bloque_top, "")
    if "id=\"fm-accesos-rapidos\"" not in txt:
        if ancla in txt:
            txt = txt.replace(ancla, reemplazo, 1)
        else:
            print(f"Aviso: no se encontro el ancla exacta en {ruta}")
    ruta.write_text(txt, encoding="utf-8")
    print(f"Actualizado: {ruta}")
