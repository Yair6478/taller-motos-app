from app import app, db
from sqlalchemy import text

sqls = [
    "ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS proximo_cambio_aceite_km INTEGER NULL",
    "ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS proximo_cambio_aceite_fecha DATE NULL",
    "ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS proxima_reparacion_sugerida TEXT NULL",
    "ALTER TABLE ordenes_trabajo ADD COLUMN IF NOT EXISTS recordatorio_enviado BOOLEAN NOT NULL DEFAULT FALSE",
    "ALTER TABLE reservas_servicio ADD COLUMN IF NOT EXISTS duracion_min INTEGER NOT NULL DEFAULT 60",
    "ALTER TABLE reservas_servicio ADD COLUMN IF NOT EXISTS motivo_cancelacion VARCHAR(255) NULL",
    "ALTER TABLE reservas_servicio ADD COLUMN IF NOT EXISTS valor_estimado NUMERIC(12, 2) NOT NULL DEFAULT 0.00",
    "ALTER TABLE reservas_servicio ADD COLUMN IF NOT EXISTS monto_avance NUMERIC(12, 2) NOT NULL DEFAULT 0.00",
    "ALTER TABLE reservas_servicio ADD COLUMN IF NOT EXISTS metodo_pago_avance VARCHAR(50) NULL",
]

with app.app_context():
    with db.engine.begin() as conn:
        for s in sqls:
            conn.execute(text(s))
print("Columnas creadas correctamente en ordenes_trabajo y reservas_servicio.")
