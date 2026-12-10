from app import db, app
from sqlalchemy import text

def reset_database():
    with app.app_context():
        # Confirmar con el usuario
        confirmacion = input("¿Estás seguro de que deseas reiniciar la base de datos? Esto eliminará todos los datos existentes. (s/n): ")
        if confirmacion.lower() != 's':
            print("Operación cancelada")
            return

        try:
            # Eliminar todas las tablas existentes
            print("Eliminando tablas existentes...")
            db.drop_all()
            
            # Crear nuevas tablas e inicializar datos
            print("Creando nuevas tablas...")
            db.create_all()
            
            # Inicializar datos básicos
            from app import init_db
            init_db()
            
            print("\nLa base de datos ha sido reiniciada exitosamente.")
            print("\nCredenciales de acceso:")
            print("-------------------------")
            print("Administrador:")
            print("  Usuario: admin")
            print("  Contraseña: admin123")
            print("\nRecepcionista:")
            print("  Usuario: recepcionista")
            print("  Contraseña: recepcionista123")
            print("\nMecánico:")
            print("  Usuario: mecanico")
            print("  Contraseña: mecanico123")
            
        except Exception as e:
            print(f"Error durante la reinicialización: {str(e)}")
            return

if __name__ == "__main__":
    reset_database() 