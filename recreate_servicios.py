from app import app, db, Servicio
from sqlalchemy import text

def recreate_servicios():
    with app.app_context():
        try:
            # Eliminar la tabla existente
            db.session.execute(text('DROP TABLE IF EXISTS servicios CASCADE'))
            db.session.commit()
            print("Tabla servicios eliminada")

            # Crear la tabla nuevamente
            db.create_all()
            print("Tabla servicios creada")

            # Agregar servicios iniciales
            servicios = [
                {
                    'nombre': 'Mantenimiento Preventivo',
                    'codigo': 'MP',
                    'descripcion': 'Servicio completo de mantenimiento preventivo',
                    'precio': 150000.00,
                    'es_adicional': False
                },
                {
                    'nombre': 'Reparación',
                    'codigo': 'REP',
                    'descripcion': 'Servicio de reparación general',
                    'precio': 200000.00,
                    'es_adicional': False
                },
                {
                    'nombre': 'Alistamiento CDA',
                    'codigo': 'CDA',
                    'descripcion': 'Preparación para Diagnóstico Automotor',
                    'precio': 80000.00,
                    'es_adicional': False
                },
                {
                    'nombre': 'Reparaciones Eléctricas',
                    'codigo': 'RE',
                    'descripcion': 'Diagnóstico y reparación eléctrica',
                    'precio': 120000.00,
                    'es_adicional': False
                }
            ]
            
            for servicio_data in servicios:
                nuevo_servicio = Servicio(**servicio_data)
                db.session.add(nuevo_servicio)
            
            db.session.commit()
            print("Servicios iniciales creados exitosamente")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    recreate_servicios() 