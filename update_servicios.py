from app import app, db, Servicio
from sqlalchemy import text

def update_servicios_table():
    with app.app_context():
        try:
            # Agregar las columnas faltantes
            db.session.execute(text('ALTER TABLE servicios ADD COLUMN IF NOT EXISTS descripcion text'))
            db.session.execute(text('ALTER TABLE servicios ADD COLUMN IF NOT EXISTS precio numeric(10,2) DEFAULT 0.00'))
            db.session.execute(text('ALTER TABLE servicios ADD COLUMN IF NOT EXISTS es_adicional boolean DEFAULT false'))
            db.session.commit()
            print("Columnas agregadas exitosamente")

            # Agregar servicios iniciales si la tabla está vacía
            if Servicio.query.count() == 0:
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
                    },
                    {
                        'nombre': 'Lavado',
                        'codigo': 'LAV',
                        'descripcion': 'Servicio de lavado completo',
                        'precio': 30000.00,
                        'es_adicional': True
                    },
                    {
                        'nombre': 'Cambio de Aceite',
                        'codigo': 'CAC',
                        'descripcion': 'Cambio de aceite y filtro',
                        'precio': 50000.00,
                        'es_adicional': True
                    }
                ]
                
                for servicio_data in servicios:
                    nuevo_servicio = Servicio(**servicio_data)
                    db.session.add(nuevo_servicio)
                
                db.session.commit()
                print("Servicios iniciales creados exitosamente")
            else:
                print("Los servicios ya existen en la base de datos")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")

if __name__ == '__main__':
    update_servicios_table() 