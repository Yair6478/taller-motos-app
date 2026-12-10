from pathlib import Path

p = Path("templates/admin_panel.html")
txt = p.read_text(encoding="utf-8")

inicio_marker = '<div class="row g-3 mb-4">'
start_idx = txt.find(inicio_marker)
if start_idx == -1:
    raise SystemExit("No se encontro <div class=\"row g-3 mb-4\">")

# Contar <div> y </div> desde start_idx para encontrar el cierre exacto del row
pos = start_idx
depth = 0
end_row_idx = -1
while pos < len(txt):
    next_open = txt.find("<div", pos)
    next_close = txt.find("</div>", pos)
    if next_close == -1:
        break
    if next_open != -1 and next_open < next_close:
        depth += 1
        pos = next_open + 4
    else:
        depth -= 1
        if depth == 0:
            end_row_idx = next_close
            break
        pos = next_close + 6

if end_row_idx == -1:
    raise SystemExit("No se pudo determinar el cierre exacto de .row.g-3.mb-4")

tarjetas_nuevas = """
    <!-- MOTOS REPRESADAS -->
    <div class="col-lg-4 col-md-6" id="fm-card-motos-represadas">
        <a href="{{ url_for('fm_motos_represadas') }}" class="text-decoration-none">
            <div class="card bg-danger text-white shadow h-100">
                <div class="card-body d-flex justify-content-between align-items-center">
                    <div>
                        <small>Motos Represadas</small>
                        <h5 class="fw-bold mb-1">Ver módulo</h5>
                        <small>Órdenes en seguimiento</small>
                    </div>
                    <i class="fas fa-tools fa-3x"></i>
                </div>
            </div>
        </a>
    </div>

    <!-- RECORDATORIOS WHATSAPP -->
    <div class="col-lg-4 col-md-6" id="fm-card-recordatorios-whatsapp">
        <a href="{{ url_for('fm_recordatorios_whatsapp') }}" class="text-decoration-none">
            <div class="card bg-success text-white shadow h-100">
                <div class="card-body d-flex justify-content-between align-items-center">
                    <div>
                        <small>Recordatorios WhatsApp</small>
                        <h5 class="fw-bold mb-1">Abrir envío</h5>
                        <small>Avisos a clientes</small>
                    </div>
                    <i class="fab fa-whatsapp fa-3x"></i>
                </div>
            </div>
        </a>
    </div>

"""

if "fm-card-motos-represadas" not in txt:
    txt = txt[:end_row_idx] + tarjetas_nuevas + txt[end_row_idx:]
    p.write_text(txt, encoding="utf-8")
    print("Tarjetas insertadas dentro de .row.g-3.mb-4 en templates/admin_panel.html")
else:
    # Si ya existian fuera del row, moverlas antes de end_row_idx
    import re
    txt_limpio = re.sub(r'\s*<!-- MOTOS REPRESADAS -->.*?<!-- RECORDATORIOS WHATSAPP -->.*?</div>\s*</div>\s*</a>\s*</div>\s*', '\n', txt, flags=re.S)
    start_idx2 = txt_limpio.find(inicio_marker)
    pos2 = start_idx2
    depth2 = 0
    end_row_idx2 = -1
    while pos2 < len(txt_limpio):
        next_open = txt_limpio.find("<div", pos2)
        next_close = txt_limpio.find("</div>", pos2)
        if next_close == -1:
            break
        if next_open != -1 and next_open < next_close:
            depth2 += 1
            pos2 = next_open + 4
        else:
            depth2 -= 1
            if depth2 == 0:
                end_row_idx2 = next_close
                break
            pos2 = next_close + 6
    txt_final = txt_limpio[:end_row_idx2] + tarjetas_nuevas + txt_limpio[end_row_idx2:]
    p.write_text(txt_final, encoding="utf-8")
    print("Tarjetas reubicadas dentro de .row.g-3.mb-4 en templates/admin_panel.html")
