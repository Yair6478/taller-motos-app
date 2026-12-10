from decimal import Decimal, ROUND_HALF_UP
from sqlalchemy import text, inspect
import app as app_mod

flask_app = app_mod.app
with flask_app.app_context():
    u1 = app_mod.db.session.get(app_mod.Usuario, 1)
    if u1:
        u1.nombre_completo = "Leonel Rueda"

    u8 = app_mod.db.session.get(app_mod.Usuario, 8)
    if u8:
        u8.nombre_completo = "Julian Rios"

    tabla_ot = app_mod.OrdenTrabajo.__tablename__
    inspector = inspect(app_mod.db.engine)
    cols_existentes = {c["name"] for c in inspector.get_columns(tabla_ot)}

    with app_mod.db.engine.begin() as conn:
        if "costo_estimado" not in cols_existentes:
            conn.execute(text(f'ALTER TABLE "{tabla_ot}" ADD COLUMN costo_estimado NUMERIC(12, 2) NOT NULL DEFAULT 0.00'))
        if "abono" not in cols_existentes:
            conn.execute(text(f'ALTER TABLE "{tabla_ot}" ADD COLUMN abono NUMERIC(12, 2) NOT NULL DEFAULT 0.00'))

    app_mod.db.session.commit()

    def q2(val):
        return Decimal(str(val or "0.00")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    print("Tabla real:", tabla_ot)
    print("Ejemplo saldo Decimal:", q2(Decimal("150000") - Decimal("50000")))
    for uid in (1, 8):
        u = app_mod.db.session.get(app_mod.Usuario, uid)
        if u:
            print(f"Usuario id={u.id} | user={u.nombre_usuario} | nombre_completo={u.nombre_completo} | rol={u.rol}")
