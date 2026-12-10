from app import app, db, ReservaServicio
from sqlalchemy import inspect

def check_reservas_structure():
    with app.app_context():
        try:
            # Obtener el inspector
            inspector = inspect(db.engine)
            
            # Verificar si la tabla existe
            if 'reservas_servicio' in inspector.get_table_names():
                print("La tabla reservas_servicio existe")
                
                # Obtener y mostrar las columnas
                columns = inspector.get_columns('reservas_servicio')
                print("\nColumnas en la tabla:")
                for column in columns:
                    print(f"- {column['name']} ({column['type']})")
                
                # Intentar obtener algunas reservas
                reservas = ReservaServicio.query.all()
                print(f"\nNúmero total de reservas: {len(reservas)}")
                
                if reservas:
                    primera = reservas[0]
                    print("\nPrimera reserva:")
                    print(f"ID: {primera.id}")
                    print(f"Cliente: {primera.nombre_cliente}")
                    try:
                        print(f"Estado: {primera.estado}")
                    except:
                        print("La columna 'estado' no existe")
            else:
                print("La tabla reservas_servicio no existe")
                
        except Exception as e:
            print(f"Error al verificar la estructura: {str(e)}")
            db.session.rollback()

if __name__ == "__main__":
    check_reservas_structure() 