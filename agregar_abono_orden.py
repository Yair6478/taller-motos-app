from pathlib import Path

# 1. Actualizar crear_orden_trabajo en app.py
p_app = Path("app.py")
txt = p_app.read_text(encoding="utf-8")

import_target = "from datetime import datetime, timezone"
if "from decimal import Decimal, InvalidOperation, ROUND_HALF_UP" not in txt:
    if import_target in txt:
        txt = txt.replace(
            import_target,
            "from decimal import Decimal, InvalidOperation, ROUND_HALF_UP\n" + import_target,
            1,
        )
    else:
        txt = "from decimal import Decimal, InvalidOperation, ROUND_HALF_UP\n" + txt

old_block = """        nueva_orden = OrdenTrabajo(
            reserva_servicio_id=reserva.id,
            mecanico_id=mecanico.id,
            diagnostico=diagnostico,
            estado='Pendiente'
        )"""

new_block = """        def _parse_monto_2dec(raw_val, default=Decimal("0.00")):
            if raw_val is None or str(raw_val).strip() == "":
                return default.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            limpio = str(raw_val).strip().replace(",", ".")
            monto = Decimal(limpio)
            if not monto.is_finite():
                raise InvalidOperation("Monto no finito")
            return monto.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        try:
            costo_estimado_val = _parse_monto_2dec(request.form.get("costo_estimado"))
            abono_val = _parse_monto_2dec(request.form.get("abono"))
        except InvalidOperation:
            flash(
                "El costo aproximado y el abono deben ser valores numéricos válidos.",
                "danger"
            )
            return redirect(url_for("crear_orden_trabajo"))

        if costo_estimado_val < Decimal("0.00") or abono_val < Decimal("0.00"):
            flash(
                "El costo aproximado y el abono no pueden ser negativos.",
                "danger"
            )
            return redirect(url_for("crear_orden_trabajo"))

        if costo_estimado_val > Decimal("0.00") and abono_val > costo_estimado_val:
            flash(
                "El abono no puede superar el costo aproximado.",
                "danger"
            )
            return redirect(url_for("crear_orden_trabajo"))

        nueva_orden = OrdenTrabajo(
            reserva_servicio_id=reserva.id,
            mecanico_id=mecanico.id,
            diagnostico=diagnostico,
            estado='Pendiente',
            costo_estimado=costo_estimado_val,
            abono=abono_val
        )"""

if old_block not in txt:
    raise SystemExit("No se encontro el bloque de creacion de OrdenTrabajo en app.py")

txt = txt.replace(old_block, new_block, 1)
p_app.write_text(txt, encoding="utf-8")
print("Actualizado app.py con costo_estimado y abono en crear_orden_trabajo")

# 2. Actualizar templates/crear_orden_trabajo.html
p_tpl = Path("templates/crear_orden_trabajo.html")
t_txt = p_tpl.read_text(encoding="utf-8")

form_campos_abono = """<!-- Costo Aproximado y Abono del Cliente -->
<div class="row mb-3">
    <div class="col-md-4">
        <label for="costo_estimado" class="form-label">
            Costo aproximado del servicio
        </label>
        <div class="input-group">
            <span class="input-group-text">$</span>
            <input type="number"
                   step="0.01"
                   min="0"
                   class="form-control"
                   id="costo_estimado"
                   name="costo_estimado"
                   value="0.00"
                   placeholder="0.00">
        </div>
    </div>

    <div class="col-md-4">
        <label for="abono" class="form-label">
            Abono inicial del cliente
        </label>
        <div class="input-group">
            <span class="input-group-text">$</span>
            <input type="number"
                   step="0.01"
                   min="0"
                   class="form-control"
                   id="abono"
                   name="abono"
                   value="0.00"
                   placeholder="0.00">
        </div>
    </div>

    <div class="col-md-4">
        <label for="saldo_estimado" class="form-label">
            Saldo aproximado pendiente
        </label>
        <div class="input-group">
            <span class="input-group-text">$</span>
            <input type="text"
                   class="form-control"
                   id="saldo_estimado"
                   value="0.00"
                   readonly>
        </div>
    </div>
</div>

<!-- Diagnóstico Inicial -->"""

if "<!-- Diagnóstico Inicial -->" not in t_txt:
    raise SystemExit("No se encontro '<!-- Diagnóstico Inicial -->' en crear_orden_trabajo.html")

if 'name="abono"' not in t_txt:
    t_txt = t_txt.replace("<!-- Diagnóstico Inicial -->", form_campos_abono, 1)

js_abono = """
    const inputCosto = document.getElementById('costo_estimado');
    const inputAbono = document.getElementById('abono');
    const inputSaldo = document.getElementById('saldo_estimado');

    function actualizarSaldoEstimado() {
        if (!inputCosto || !inputAbono || !inputSaldo) return;
        const costoNum = parseFloat(inputCosto.value);
        const abonoNum = parseFloat(inputAbono.value);
        const costoCents = Number.isFinite(costoNum) && costoNum > 0 ? Math.round(costoNum * 100) : 0;
        const abonoCents = Number.isFinite(abonoNum) && abonoNum > 0 ? Math.round(abonoNum * 100) : 0;
        const saldoCents = Math.max(0, costoCents - abonoCents);
        inputSaldo.value = (saldoCents / 100).toFixed(2);
    }

    if (inputCosto) inputCosto.addEventListener('input', actualizarSaldoEstimado);
    if (inputAbono) inputAbono.addEventListener('input', actualizarSaldoEstimado);
    actualizarSaldoEstimado();
"""

if "actualizarSaldoEstimado" not in t_txt:
    t_txt = t_txt.replace("});\n</script>", js_abono + "});\n</script>", 1)

p_tpl.write_text(t_txt, encoding="utf-8")
print("Actualizado templates/crear_orden_trabajo.html con campos de costo_estimado, abono y saldo")

# 3. Mostrar resumen de abono en templates/mecanico/ver_orden.html si existe
p_ver = Path("templates/mecanico/ver_orden.html")
if p_ver.exists():
    v_txt = p_ver.read_text(encoding="utf-8")
    if "orden.abono" not in v_txt:
        bloque_ver = """
<div class="card mb-3">
    <div class="card-header">
        <strong>Resumen Financiero de la Orden</strong>
    </div>
    <div class="card-body">
        {% set costo_est = (orden.costo_estimado or 0) %}
        {% set abono_cli = (orden.abono or 0) %}
        {% set saldo_pend = (costo_est - abono_cli) if (costo_est - abono_cli) > 0 else 0 %}
        <p class="mb-1"><strong>Costo aproximado:</strong> ${{ "%.2f"|format(costo_est|float) }}</p>
        <p class="mb-1"><strong>Abono registrado:</strong> ${{ "%.2f"|format(abono_cli|float) }}</p>
        <p class="mb-0"><strong>Saldo pendiente estimado:</strong> ${{ "%.2f"|format(saldo_pend|float) }}</p>
    </div>
</div>
"""
        if "{% endblock %}" in v_txt:
            v_txt = v_txt.replace("{% endblock %}", bloque_ver + "\n{% endblock %}", 1)
        else:
            v_txt = v_txt + bloque_ver
        p_ver.write_text(v_txt, encoding="utf-8")
        print("Actualizado templates/mecanico/ver_orden.html con resumen de abono")
