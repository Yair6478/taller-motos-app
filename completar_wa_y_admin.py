from pathlib import Path

# 1. Crear templates/fm_recordatorios_wa.html con enlaces para cliente y administrador
tpl_wa = Path("templates/fm_recordatorios_wa.html")
contenido_wa = """{% extends "base.html" %}

{% block title %}Recordatorios WhatsApp - Familia Motera{% endblock %}

{% block content %}
<div class="content-section">
    <h2 class="section-title">Recordatorios de Mantenimiento por WhatsApp</h2>

    {% if not pendientes %}
        <div class="alert alert-info">
            No hay órdenes con próximo cambio de aceite o reparación sugerida registradas por ahora.
        </div>
    {% else %}
        <div class="table-responsive">
            <table class="table table-striped align-middle">
                <thead>
                    <tr>
                        <th>Orden</th>
                        <th>Cliente</th>
                        <th>Moto</th>
                        <th>Detalle Programado</th>
                        <th>WhatsApp Cliente</th>
                        <th>WhatsApp Admin</th>
                    </tr>
                </thead>
                <tbody>
                    {% for item in pendientes %}
                        {% set o = item.orden %}
                        {% set wa = item.wa %}
                        {% set moto = o.motocicleta if o.motocicleta is defined else None %}
                        {% set cli = moto.cliente if moto and moto.cliente is defined else None %}
                        <tr>
                            <td>#{{ o.id }}</td>
                            <td>{{ cli.nombre if cli and cli.nombre else "Cliente" }}</td>
                            <td>{{ moto.placa if moto and moto.placa else "N/A" }}</td>
                            <td>
                                {% if o.proximo_cambio_aceite_fecha %}
                                    <div>Fecha aceite: {{ o.proximo_cambio_aceite_fecha.strftime("%d/%m/%Y") }}</div>
                                {% endif %}
                                {% if o.proximo_cambio_aceite_km %}
                                    <div>KM aceite: {{ o.proximo_cambio_aceite_km }} km</div>
                                {% endif %}
                                {% if o.proxima_reparacion_sugerida %}
                                    <div>Revisión/Reparación: {{ o.proxima_reparacion_sugerida }}</div>
                                {% endif %}
                            </td>
                            <td>
                                {% if wa.url_cliente and wa.url_cliente != "#" %}
                                    <a href="{{ wa.url_cliente }}" target="_blank" rel="noopener" class="btn btn-sm btn-success">
                                        Enviar a Cliente
                                    </a>
                                {% else %}
                                    <span class="text-muted">Sin teléfono</span>
                                {% endif %}
                            </td>
                            <td>
                                {% if wa.url_admin and wa.url_admin != "#" and "573000000000" not in wa.url_admin %}
                                    <a href="{{ wa.url_admin }}" target="_blank" rel="noopener" class="btn btn-sm btn-outline-success">
                                        Enviar a Admin
                                    </a>
                                {% else %}
                                    <span class="text-muted">Número admin pendiente</span>
                                {% endif %}
                            </td>
                        </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    {% endif %}
</div>
{% endblock %}
"""
tpl_wa.write_text(contenido_wa, encoding="utf-8")
print("Creada plantilla templates/fm_recordatorios_wa.html")

# 2. Ajustar fm_crear_segundo_admin en app.py para usar nombre_usuario y nombre_completo
p_app = Path("app.py")
txt = p_app.read_text(encoding="utf-8")

old_route = """@app.route("/fm/usuarios/crear-admin", methods=["POST"])
@login_required
def fm_crear_segundo_admin():
    if getattr(current_user, "rol", None) != "administrador":
        abort(403)
    nombre = (request.form.get("nombre") or "").strip()
    username = (request.form.get("username") or "").strip()
    email = (request.form.get("email") or "").strip()
    password = request.form.get("password") or ""
    if not (nombre and username and password):
        flash("Completa nombre, usuario y contrasena para el nuevo administrador.", "warning")
        return redirect(request.referrer or url_for("index"))
    if Usuario.query.filter_by(username=username).first():
        flash("Ese nombre de usuario ya existe.", "danger")
        return redirect(request.referrer or url_for("index"))

    u_kwargs = {"nombre": nombre, "username": username, "rol": "administrador"}
    if hasattr(Usuario, "email"):
        u_kwargs["email"] = email or f"{username}@familiamotera.local"
    if hasattr(Usuario, "password_hash"):
        u_kwargs["password_hash"] = generate_password_hash(password)
    elif hasattr(Usuario, "password"):
        u_kwargs["password"] = generate_password_hash(password)
    if hasattr(Usuario, "activo"):
        u_kwargs["activo"] = True

    db.session.add(Usuario(**u_kwargs))
    db.session.commit()
    flash("Nuevo usuario con rol administrador creado correctamente.", "success")
    return redirect(request.referrer or url_for("index"))"""

new_route = """@app.route("/fm/usuarios/crear-admin", methods=["POST"])
@login_required
def fm_crear_segundo_admin():
    rol_actual = str(getattr(current_user, "rol", "") or "").strip().lower()
    if rol_actual not in ("admin", "administrador"):
        abort(403)
    nombre_completo = (request.form.get("nombre_completo") or request.form.get("nombre") or "").strip()
    nombre_usuario = (request.form.get("nombre_usuario") or request.form.get("username") or "").strip()
    password = request.form.get("password") or ""
    rol_nuevo = str(request.form.get("rol") or "administrador").strip().lower()
    if rol_nuevo not in ("admin", "administrador"):
        rol_nuevo = "administrador"
    if not (nombre_completo and nombre_usuario and password):
        flash("Completa nombre completo, usuario y contraseña para el nuevo administrador.", "warning")
        return redirect(request.referrer or url_for("index"))
    if Usuario.query.filter_by(nombre_usuario=nombre_usuario).first():
        flash("Ese nombre de usuario ya existe.", "danger")
        return redirect(request.referrer or url_for("index"))

    u_kwargs = {
        "nombre_completo": nombre_completo,
        "nombre_usuario": nombre_usuario,
        "rol": rol_nuevo,
    }
    if hasattr(Usuario, "password_hash"):
        u_kwargs["password_hash"] = generate_password_hash(password)
    elif hasattr(Usuario, "password"):
        u_kwargs["password"] = generate_password_hash(password)
    if hasattr(Usuario, "activo"):
        u_kwargs["activo"] = True

    db.session.add(Usuario(**u_kwargs))
    db.session.commit()
    flash("Nuevo usuario administrador creado correctamente.", "success")
    return redirect(request.referrer or url_for("index"))"""

if old_route in txt:
    txt = txt.replace(old_route, new_route, 1)
    p_app.write_text(txt, encoding="utf-8")
    print("Actualizada ruta fm_crear_segundo_admin en app.py")
else:
    print("No se encontro el bloque exacto de fm_crear_segundo_admin; revisa la linea 4368")
