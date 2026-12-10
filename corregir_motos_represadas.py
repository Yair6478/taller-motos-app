from pathlib import Path

p = Path("app.py")
txt = p.read_text(encoding="utf-8")

viejo = """    limite = datetime.now() - timedelta(days=DIAS_MOTO_REPRESADA)
    campo_fecha = OrdenTrabajo.fecha_ingreso if hasattr(OrdenTrabajo, "fecha_ingreso") else OrdenTrabajo.id
    ordenes = OrdenTrabajo.query.filter(
        OrdenTrabajo.estado.notin_(["completada", "entregada", "cancelada", "finalizada"]),
        campo_fecha <= limite
    ).all()"""

nuevo = """    limite = datetime.now() - timedelta(days=DIAS_MOTO_REPRESADA)
    campo_fecha = (
        OrdenTrabajo.fecha_inicio
        if hasattr(OrdenTrabajo, "fecha_inicio")
        else getattr(OrdenTrabajo, "fecha_ingreso", None)
    )
    filtros = [
        OrdenTrabajo.estado.notin_(["completada", "entregada", "cancelada", "finalizada"]),
    ]
    if campo_fecha is not None:
        filtros.append(campo_fecha.isnot(None))
        filtros.append(campo_fecha <= limite)
    ordenes = OrdenTrabajo.query.filter(*filtros).all()"""

if viejo not in txt:
    raise SystemExit("No se encontro el bloque exacto en app.py")

p.write_text(txt.replace(viejo, nuevo, 1), encoding="utf-8")
print("Actualizado: app.py (fm_motos_represadas usando fecha_inicio)")
