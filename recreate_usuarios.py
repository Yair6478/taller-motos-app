from app import app, db, Usuario
from sqlalchemy import text

def recreate_usuarios():
    with app.app_context():
        try:
            # Eliminar la tabla existente
            db.session.execute(text('DROP TABLE IF EXISTS usuarios CASCADE'))
            db.session.commit()
            print("Tabla usuarios eliminada")

            # Crear la tabla nuevamente
            db.create_all()
            print("Tabla usuarios creada")

            # Crear usuario recepcionista
            recepcionista = Usuario(
                nombre_usuario='recepcionista',
                rol='recepcionista'
            )
            recepcionista.set_password('recepcionista123')
            db.session.add(recepcionista)

            # Crear usuario admin
            admin = Usuario(
                nombre_usuario='admin',
                rol='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)

            # Guardar cambios
            db.session.commit()
            print("Usuarios creados exitosamente")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    recreate_usuarios() 