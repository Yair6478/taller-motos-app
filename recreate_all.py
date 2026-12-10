import os
import sys
from app import db, app

def run_script(script_name):
    print(f"\nEjecutando {script_name}...")
    try:
        result = os.system(f"python {script_name}")
        if result != 0:
            print(f"Error al ejecutar {script_name}")
            sys.exit(1)
        print(f"✓ {script_name} ejecutado correctamente")
    except Exception as e:
        print(f"Error al ejecutar {script_name}: {str(e)}")
        sys.exit(1)

def recreate_all():
    with app.app_context():
        # Eliminar todas las tablas existentes
        print("Eliminando todas las tablas...")
        db.drop_all()
        print("✓ Tablas eliminadas correctamente")
        
        # Crear todas las tablas nuevamente
        print("Creando todas las tablas...")
        db.create_all()
        print("✓ Tablas creadas correctamente")

    # Ejecutar scripts en orden
    scripts = [
        'recreate_usuarios.py',      # Primero usuarios
        'recreate_servicios.py',     # Luego servicios
        'recreate_reservas.py',      # Después reservas
        'recreate_ordenes.py',       # Luego órdenes de trabajo
        'recreate_facturas.py'       # Finalmente facturas
    ]

    for script in scripts:
        run_script(script)

    print("\n✓ Todas las tablas han sido recreadas exitosamente")

if __name__ == "__main__":
    recreate_all() 