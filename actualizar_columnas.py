from app import db, app
from sqlalchemy import text

def actualizar_columnas():
    with app.app_context():
        try:
            # Modificar la columna estado en la tabla ordenes_trabajo
            db.session.execute(text('ALTER TABLE ordenes_trabajo ALTER COLUMN estado TYPE character varying(50);'))
            
            # También actualizar la columna estado en reservas_servicio para mantener consistencia
            db.session.execute(text('ALTER TABLE reservas_servicio ALTER COLUMN estado TYPE character varying(50);'))
            
            db.session.commit()
            print("Columnas actualizadas correctamente")
            
        except Exception as e:
            db.session.rollback()
            print(f"Error al actualizar las columnas: {str(e)}")
            raise

if __name__ == '__main__':
    actualizar_columnas() 