from app import app, db
from sqlalchemy import text

def recreate_servicios_adicionales_orden():
    with app.app_context():
        try:
            # Eliminar la tabla existente
            db.session.execute(text('DROP TABLE IF EXISTS servicios_adicionales_orden CASCADE'))
            db.session.commit()
            print("Tabla servicios_adicionales_orden eliminada")

            # Crear la tabla nuevamente
            db.create_all()
            print("Tabla servicios_adicionales_orden creada")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    recreate_servicios_adicionales_orden() 