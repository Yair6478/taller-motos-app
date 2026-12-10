from pathlib import Path
from datetime import datetime
import re

app_path = Path("app.py")
if not app_path.exists():
    raise FileNotFoundError("No se encontro app.py en la carpeta actual.")

src = app_path.read_text(encoding="utf-8")
backup_name = f"app.py.bak_cambios_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
Path(backup_name).write_text(src, encoding="utf-8")

bloque = '''
# === INICIO CAMBIOS FAMILIA MOTERA (6 REQUERIMIENTOS) ===
from decimal import Decimal, ROUND_HALF_UP
from datetime import timedelta
from urllib.parse import quote
from werkzeug.security import generate_password_hash

CAPACIDAD_SIMULTANEA_TALLER = 3
DIAS_MOTO_REPRESADA = 2
ADMIN_WHATSAPP_NUMERO = "573000000000"  # Reemplazar por el numero del administrador


def _fm_money(valor):
    return Decimal(str(valor or "0")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _fm_cupo_disponible(inicio_dt, duracion_min=60, excluir_reserva_id=None):
    fin_dt = inicio_dt + timedelta(minutes=int(duracion_min or 60))
    query = ReservaServicio.query.filter(
        ReservaServicio.estado.in_(["pendiente", "confirmada", "reagendada"])
    )
    if excluir_reserva_id:
        query = query.filter(ReservaServicio.id != excluir_reserva_id)

    cruces = 0
    for c in query.all():
        c_inicio = getattr(c, "fecha_hora", None) or getattr(c, "fecha", None)
        if not c_inicio:
            continue
        c_fin = c_inicio + timedelta(minutes=int(getattr(c, "duracion_min", 60) or 60))
        if inicio_dt < c_fin and fin_dt > c_inicio:
            cruces += 1
    return cruces < CAPACIDAD_SIMULTANEA_TALLER


def _fm_links_whatsapp(orden):
    moto = getattr(orden, "motocicleta", None)
    cliente = getattr(moto, "cliente", None) if moto else None
    tel_raw = "".join(ch for ch in str(getattr(cliente, "telefono", "") or "") if ch.isdigit())
    if tel_raw and not tel_raw.startswith("57"):
        tel_raw = f"57{tel_raw}"

    detalles = []
    fecha_aceite = getattr(orden, "proximo_cambio_aceite_fecha", None)
    km_aceite = getattr(orden, "proximo_cambio_aceite_km", None)
    rep_sug = getattr(orden, "proxima_reparacion_sugerida", None)
    if fecha_aceite:
        detalles.append(f"cambio de aceite ({fecha_aceite.strftime('%d/%m/%Y')})")
    if km_aceite:
        detalles.append(f"cambio de aceite a los {km_aceite} km")
    if rep_sug:
        detalles.append(f"reparacion/revision: {rep_sug}")
    resumen = ", ".join(detalles) if detalles else "mantenimiento programado por criterio tecnico"

    nombre_cli = getattr(cliente, "nombre", "Cliente")
    placa_moto = getattr(moto, "placa", "N/A")
    msg_cli = (
        f"Hola {nombre_cli}, te escribimos de Familia Motera. "
        f"Tu motocicleta placa {placa_moto} tiene registrado: {resumen}."
    )
    msg_adm = (
        f"Recordatorio Familia Motera | Cliente: {nombre_cli} ({getattr(cliente, 'telefono', 'Sin tel')}) | "
        f"Moto: {placa_moto} | Pendiente: {resumen}"
    )
    return {
        "url_cliente": f"https://wa.me/{tel_raw}?text={quote(msg_cli)}" if tel_raw else "#",
        "url_admin": f"https://wa.me/{ADMIN_WHATSAPP_NUMERO}?text={quote(msg_adm)}"
    }


@app.route("/fm/orden/<int:orden_id>/criterio-tecnico", methods=["POST"])
@login_required
def fm_guardar_criterio_tecnico(orden_id):
    if getattr(current_user, "rol", None) not in ("mecanicos", "mecanico", "administrador"):
        abort(403)
    orden = OrdenTrabajo.query.get_or_404(orden_id)
    km_val = request.form.get("proximo_cambio_aceite_km", "").strip()
    fecha_val = request.form.get("proximo_cambio_aceite_fecha", "").strip()
    rep_val = request.form.get("proxima_reparacion_sugerida", "").strip()

    orden.proximo_cambio_aceite_km = int(km_val) if km_val else None
    orden.proximo_cambio_aceite_fecha = datetime.strptime(fecha_val, "%Y-%m-%d").date() if fecha_val else None
    orden.proxima_reparacion_sugerida = rep_val or None
    if hasattr(orden, "recordatorio_enviado"):
        orden.recordatorio_enviado = False

    db.session.commit()
    flash("Criterio tecnico guardado sin calculo automatico del sistema.", "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/fm/citas/<int:cita_id>/gestionar", methods=["POST"])
@login_required
def fm_gestionar_cita(cita_id):
    if getattr(current_user, "rol", None) not in ("administrador", "recepcionista"):
        abort(403)
    cita = ReservaServicio.query.get_or_404(cita_id)
    accion = (request.form.get("accion") or "").strip().lower()
    campo_fecha = "fecha_hora" if hasattr(cita, "fecha_hora") else "fecha"
    fecha_actual = getattr(cita, campo_fecha)
    duracion = int(getattr(cita, "duracion_min", 60) or 60)

    if accion == "confirmar":
        if not _fm_cupo_disponible(fecha_actual, duracion, excluir_reserva_id=cita.id):
            flash("No hay agenda disponible en ese horario para confirmar.", "danger")
            return redirect(request.referrer or url_for("index"))
        cita.estado = "confirmada"
    elif accion == "reagendar":
        nueva_str = (request.form.get("nueva_fecha_hora") or "").strip()
        if not nueva_str:
            flash("Debes indicar la nueva fecha y hora.", "warning")
            return redirect(request.referrer or url_for("index"))
        nueva_dt = datetime.strptime(nueva_str, "%Y-%m-%dT%H:%M")
        if not _fm_cupo_disponible(nueva_dt, duracion, excluir_reserva_id=cita.id):
            flash("El horario elegido no tiene cupo disponible en la agenda.", "danger")
            return redirect(request.referrer or url_for("index"))
        setattr(cita, campo_fecha, nueva_dt)
        cita.estado = "reagendada"
    elif accion == "cancelar":
        cita.estado = "cancelada"
        if hasattr(cita, "motivo_cancelacion"):
            cita.motivo_cancelacion = (request.form.get("motivo_cancelacion") or "").strip() or None
    else:
        flash("Accion de cita no valida.", "warning")
        return redirect(request.referrer or url_for("index"))

    db.session.commit()
    flash(f"Cita actualizada a estado: {cita.estado}.", "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/fm/motos-represadas")
@login_required
def fm_motos_represadas():
    if getattr(current_user, "rol", None) not in ("administrador", "recepcionista", "mecanicos", "mecanico"):
        abort(403)
    limite = datetime.now() - timedelta(days=DIAS_MOTO_REPRESADA)
    campo_fecha = OrdenTrabajo.fecha_ingreso if hasattr(OrdenTrabajo, "fecha_ingreso") else OrdenTrabajo.id
    ordenes = OrdenTrabajo.query.filter(
        OrdenTrabajo.estado.notin_(["completada", "entregada", "cancelada", "finalizada"]),
        campo_fecha <= limite
    ).all()
    items = [{"orden": o, "wa": _fm_links_whatsapp(o)} for o in ordenes]
    return render_template("fm_motos_represadas.html", items=items, dias_limite=DIAS_MOTO_REPRESADA)


@app.route("/fm/citas/crear-con-avance", methods=["POST"])
@login_required
def fm_crear_cita_con_avance():
    if getattr(current_user, "rol", None) not in ("administrador", "recepcionista"):
        abort(403)
    cliente_id = int(request.form["cliente_id"])
    motocicleta_id = int(request.form["motocicleta_id"])
    fecha_dt = datetime.strptime(request.form["fecha_hora"], "%Y-%m-%dT%H:%M")
    duracion_min = int(request.form.get("duracion_min") or 60)
    valor_est = _fm_money(request.form.get("valor_estimado"))
    avance = _fm_money(request.form.get("monto_avance"))
    metodo_pago = (request.form.get("metodo_pago_avance") or "").strip() or None

    if not _fm_cupo_disponible(fecha_dt, duracion_min):
        flash("No hay cupo disponible en la agenda para esa fecha y hora.", "danger")
        return redirect(request.referrer or url_for("index"))
    if valor_est > 0 and avance > valor_est:
        flash("El avance no puede ser mayor al costo aproximado.", "danger")
        return redirect(request.referrer or url_for("index"))

    kwargs = {
        "cliente_id": cliente_id,
        "motocicleta_id": motocicleta_id,
        "estado": "confirmada",
    }
    if hasattr(ReservaServicio, "fecha_hora"):
        kwargs["fecha_hora"] = fecha_dt
    elif hasattr(ReservaServicio, "fecha"):
        kwargs["fecha"] = fecha_dt
    if hasattr(ReservaServicio, "duracion_min"):
        kwargs["duracion_min"] = duracion_min
    if hasattr(ReservaServicio, "valor_estimado"):
        kwargs["valor_estimado"] = valor_est
    if hasattr(ReservaServicio, "monto_avance"):
        kwargs["monto_avance"] = avance
    if hasattr(ReservaServicio, "metodo_pago_avance"):
        kwargs["metodo_pago_avance"] = metodo_pago

    nueva = ReservaServicio(**kwargs)
    db.session.add(nueva)
    db.session.commit()
    flash("Cita creada con registro de avance correctamente.", "success")
    return redirect(request.referrer or url_for("index"))


@app.route("/fm/recordatorios-whatsapp")
@login_required
def fm_recordatorios_whatsapp():
    if getattr(current_user, "rol", None) not in ("administrador", "recepcionista"):
        abort(403)
    ordenes = OrdenTrabajo.query.all()
    pendientes = []
    for o in ordenes:
        if (
            getattr(o, "proximo_cambio_aceite_km", None)
            or getattr(o, "proximo_cambio_aceite_fecha", None)
            or getattr(o, "proxima_reparacion_sugerida", None)
        ):
            pendientes.append({"orden": o, "wa": _fm_links_whatsapp(o)})
    return render_template("fm_recordatorios_wa.html", pendientes=pendientes)


@app.route("/fm/usuarios/crear-admin", methods=["POST"])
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
    return redirect(request.referrer or url_for("index"))
# === FIN CAMBIOS FAMILIA MOTERA (6 REQUERIMIENTOS) ===
'''

if "# === INICIO CAMBIOS FAMILIA MOTERA (6 REQUERIMIENTOS) ===" not in src:
    match = re.search(r'^\s*if\s+__name__\s*==\s*["\']__main__["\']\s*:', src, flags=re.MULTILINE)
    if match:
        src = src[:match.start()] + bloque + "\n\n" + src[match.start():]
    else:
        src = src + "\n" + bloque
    app_path.write_text(src, encoding="utf-8")

Path("templates").mkdir(exist_ok=True)
Path("templates/fm_motos_represadas.html").write_text(
'''{% extends "base.html" %}
{% block content %}
<div class="container mt-4">
  <h3>Motos Represadas en el Taller ({{ dias_limite }}+ dias)</h3>
  <table class="table table-bordered table-striped mt-3">
    <thead>
      <tr><th>Orden</th><th>Placa</th><th>Cliente</th><th>Estado</th><th>WhatsApp</th></tr>
    </thead>
    <tbody>
      {% for item in items %}
      <tr>
        <td>#{{ item.orden.id }}</td>
        <td>{{ item.orden.motocicleta.placa if item.orden.motocicleta else 'N/A' }}</td>
        <td>{{ item.orden.motocicleta.cliente.nombre if item.orden.motocicleta and item.orden.motocicleta.cliente else 'N/A' }}</td>
        <td>{{ item.orden.estado }}</td>
        <td>
          <a href="{{ item.wa.url_cliente }}" target="_blank" class="btn btn-sm btn-success">Cliente</a>
          <a href="{{ item.wa.url_admin }}" target="_blank" class="btn btn-sm btn-dark">Admin</a>
        </td>
      </tr>
      {% else %}
      <tr><td colspan="5">No hay motos represadas actualmente.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''', encoding="utf-8")

Path("templates/fm_recordatorios_wa.html").write_text(
'''{% extends "base.html" %}
{% block content %}
<div class="container mt-4">
  <h3>Recordatorios de Mantenimiento por WhatsApp</h3>
  <table class="table table-bordered mt-3">
    <thead>
      <tr><th>Orden</th><th>Moto</th><th>Criterio Tecnico</th><th>Enviar WhatsApp</th></tr>
    </thead>
    <tbody>
      {% for row in pendientes %}
      <tr>
        <td>#{{ row.orden.id }}</td>
        <td>{{ row.orden.motocicleta.placa if row.orden.motocicleta else 'N/A' }}</td>
        <td>
          {% if row.orden.proximo_cambio_aceite_km %}Aceite: {{ row.orden.proximo_cambio_aceite_km }} km. {% endif %}
          {% if row.orden.proximo_cambio_aceite_fecha %}Fecha: {{ row.orden.proximo_cambio_aceite_fecha }}. {% endif %}
          {% if row.orden.proxima_reparacion_sugerida %}Reparacion: {{ row.orden.proxima_reparacion_sugerida }}{% endif %}
        </td>
        <td>
          <a href="{{ row.wa.url_cliente }}" target="_blank" class="btn btn-sm btn-success">WhatsApp Cliente</a>
          <a href="{{ row.wa.url_admin }}" target="_blank" class="btn btn-sm btn-primary">WhatsApp Admin</a>
        </td>
      </tr>
      {% else %}
      <tr><td colspan="4">Sin recordatorios registrados por el tecnico.</td></tr>
      {% endfor %}
    </tbody>
  </table>
</div>
{% endblock %}
''', encoding="utf-8")

print("Respaldo creado:", backup_name)
print("Cambios aplicados en app.py y plantillas fm_motos_represadas.html / fm_recordatorios_wa.html")
