from pathlib import Path

# 1. admin_panel.html: quitar fila de botones y añadir 2 tarjetas en .row.g-3.mb-4
p_admin = Path("templates/admin_panel.html")
txt_admin = p_admin.read_text(encoding="utf-8")

vieja_fila_botones = """    <!-- === ACCESOS DIRECTOS FAMILIA MOTERA === -->
    <div class="d-flex flex-wrap gap-2 mb-4" id="fm-accesos-rapidos">
        <a href="{{ url_for('fm_motos_represadas') }}" class="btn btn-danger fw-bold shadow-sm">
            <i class="fas fa-motorcycle me-1"></i> Motos Represadas
        </a>
        <a href="{{ url_for('fm_recordatorios_whatsapp') }}" class="btn btn-success fw-bold shadow-sm">
            <i class="fab fa-whatsapp me-1"></i> Recordatorios WhatsApp
        </a>
    </div>"""

tarjetas_admin = """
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
</div>"""

txt_admin = txt_admin.replace(vieja_fila_botones + "\n\n", "").replace(vieja_fila_botones + "\n", "").replace(vieja_fila_botones, "")

ancla_admin = """                    <i class="fas fa-dollar-sign fa-3x"></i>

                </div>

            </div>

        </a>
    </div>

</div>"""

if "id=\"fm-card-motos-represadas\"" not in txt_admin:
    if ancla_admin in txt_admin:
        txt_admin = txt_admin.replace(
            ancla_admin,
            """                    <i class="fas fa-dollar-sign fa-3x"></i>

                </div>

            </div>

        </a>
    </div>""" + tarjetas_admin,
            1,
        )
    else:
        print("Aviso: no se encontro el cierre exacto de .row.g-3.mb-4 en admin_panel.html")

p_admin.write_text(txt_admin, encoding="utf-8")
print("Actualizado: templates/admin_panel.html")

# 2. panel_recepcionista.html: quitar fila de botones y añadir 2 tarjetas en .row.mb-4
p_rec = Path("templates/panel_recepcionista.html")
txt_rec = p_rec.read_text(encoding="utf-8")

txt_rec = txt_rec.replace(vieja_fila_botones + "\n\n", "").replace(vieja_fila_botones + "\n", "").replace(vieja_fila_botones, "")

tarjetas_rec = """
    <!-- Accesos Rápidos: Motos Represadas y Recordatorios WhatsApp -->
    <div class="row mb-4" id="fm-accesos-tarjetas-recepcion">
        <div class="col-md-6 mb-3">
            <a href="{{ url_for('fm_motos_represadas') }}" class="text-decoration-none">
                <div class="card bg-danger text-white h-100 border-0 shadow-sm">
                    <div class="card-body d-flex justify-content-between align-items-center">
                        <div>
                            <h5 class="card-title fw-bold mb-1">Motos Represadas</h5>
                            <small><i class="fas fa-tools"></i> Ir al módulo de motos represadas</small>
                        </div>
                        <i class="fas fa-motorcycle fa-2x"></i>
                    </div>
                </div>
            </a>
        </div>

        <div class="col-md-6 mb-3">
            <a href="{{ url_for('fm_recordatorios_whatsapp') }}" class="text-decoration-none">
                <div class="card bg-success text-white h-100 border-0 shadow-sm">
                    <div class="card-body d-flex justify-content-between align-items-center">
                        <div>
                            <h5 class="card-title fw-bold mb-1">Recordatorios WhatsApp</h5>
                            <small><i class="fab fa-whatsapp"></i> Ir a recordatorios por WhatsApp</small>
                        </div>
                        <i class="fab fa-whatsapp fa-2x"></i>
                    </div>
                </div>
            </a>
        </div>
    </div>"""

ancla_rec = """    <!-- Dashboard de Accesos Rápidos (Recepcionista) -->"""
if "id=\"fm-accesos-tarjetas-recepcion\"" not in txt_rec:
    if ancla_rec in txt_rec:
        txt_rec = txt_rec.replace(ancla_rec, tarjetas_rec + "\n\n    " + ancla_rec, 1)
    else:
        print("Aviso: no se encontro el ancla en panel_recepcionista.html")

p_rec.write_text(txt_rec, encoding="utf-8")
print("Actualizado: templates/panel_recepcionista.html")
