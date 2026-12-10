from app import app, db
from sqlalchemy import text

def update_factura_structure():
    with app.app_context():
        try:
            # Añadir las columnas faltantes
            db.session.execute(text("""
                ALTER TABLE factura 
                ADD COLUMN IF NOT EXISTS numero_factura VARCHAR(20) UNIQUE,
                ADD COLUMN IF NOT EXISTS subtotal NUMERIC(10,2),
                ADD COLUMN IF NOT EXISTS iva NUMERIC(10,2),
                ADD COLUMN IF NOT EXISTS mano_obra NUMERIC(10,2),
                ADD COLUMN IF NOT EXISTS estado VARCHAR(20) DEFAULT 'Pendiente',
                ADD COLUMN IF NOT EXISTS metodo_pago VARCHAR(50),
                ADD COLUMN IF NOT EXISTS notas TEXT;
            """))
            
            # Actualizar la columna numero_factura para las facturas existentes
            db.session.execute(text("""
                UPDATE factura 
                SET numero_factura = 'FAC-' || LPAD(id::text, 3, '0') 
                WHERE numero_factura IS NULL;
            """))
            
            # Hacer numero_factura NOT NULL después de asignar valores
            db.session.execute(text("""
                ALTER TABLE factura 
                ALTER COLUMN numero_factura SET NOT NULL;
            """))
            
            db.session.commit()
            print("Estructura de la tabla factura actualizada exitosamente")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")
            raise e

if __name__ == '__main__':
    update_factura_structure() 