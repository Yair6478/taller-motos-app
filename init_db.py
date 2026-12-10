from app import app, db, Usuario, Servicio
from werkzeug.security import generate_password_hash

def init_db():
    with app.app_context():
        try:
            # Crear todas las tablas
            db.create_all()
            print("Tablas creadas exitosamente")

            # Crear usuarios por defecto si no existen
            if Usuario.query.count() == 0:
                usuarios_default = [
                    {
                        'nombre_usuario': 'admin',
                        'password_hash': generate_password_hash('admin123'),
                        'rol': 'admin'
                    },
                    {
                        'nombre_usuario': 'recepcionista',
                        'password_hash': generate_password_hash('recepcionista123'),
                        'rol': 'recepcionista'
                    },
                    {
                        'nombre_usuario': 'mecanico',
                        'password_hash': generate_password_hash('mecanico123'),
                        'rol': 'mecanico'
                    }
                ]
                
                for usuario_data in usuarios_default:
                    nuevo_usuario = Usuario(**usuario_data)
                    db.session.add(nuevo_usuario)
                
                db.session.commit()
                print("Usuarios creados exitosamente")
            else:
                print("Los usuarios ya existen")

            # Crear servicios iniciales si no existen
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
                    }
                ]
                
                for servicio_data in servicios:
                    nuevo_servicio = Servicio(**servicio_data)
                    db.session.add(nuevo_servicio)
                
                db.session.commit()
                print("Servicios creados exitosamente")
            else:
                print("Los servicios ya existen")

        except Exception as e:
            db.session.rollback()
            print(f"Error al inicializar la base de datos: {str(e)}")
            raise e

if __name__ == "__main__":
    init_db() 