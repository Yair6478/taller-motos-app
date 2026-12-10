from app import app, db, ReservaServicio, Servicio, Cliente, Motocicleta
from sqlalchemy import text
from datetime import datetime, timedelta

def recreate_reservas():
    with app.app_context():
        try:
            # Eliminar la tabla si existe
            db.session.execute(text('DROP TABLE IF EXISTS reservas_servicio CASCADE'))
            db.session.commit()
            print("Tabla reservas_servicio eliminada")
            
            # Crear la tabla nuevamente
            db.create_all()
            print("Tabla reservas_servicio recreada")
            
            # Crear un cliente de prueba si no existe
            cliente = Cliente.query.filter_by(nombre="Yair Alfonso Cabrales Diaz").first()
            if not cliente:
                cliente = Cliente(
                    nombre="Yair Alfonso Cabrales Diaz",
                    email="yair@test.com",
                    telefono="3001234567"
                )
                db.session.add(cliente)
                db.session.commit()
                print("Cliente de prueba creado")

            # Crear una moto de prueba si no existe
            moto = Motocicleta.query.filter_by(placa="ABC123").first()
            if not moto:
                moto = Motocicleta(
                    marca="Honda",
                    modelo="CBR 250",
                    placa="ABC123",
                    cliente_id=cliente.id
                )
                db.session.add(moto)
                db.session.commit()
                print("Moto de prueba creada")
            
            # Obtener servicios
            servicios = Servicio.query.all()
            if not servicios:
                print("Error: No se encontraron servicios")
                return
            
            # Crear citas de prueba
            fecha_hoy = datetime.now()
            citas = [
                {
                    'nombre_cliente': "Yair Alfonso Cabrales Diaz",
                    'email': "yair@test.com",
                    'telefono': "3001234567",
                    'fecha_hora': fecha_hoy + timedelta(hours=2),
                    'mensaje': "Servicio de mantenimiento preventivo",
                    'tipo_servicio': servicios[0].id,  # Mantenimiento Preventivo
                    'motocicleta_id': moto.id,
                    'cliente_id': cliente.id,
                    'estado': 'Pendiente'
                },
                {
                    'nombre_cliente': "Yair Alfonso Cabrales Diaz",
                    'email': "yair@test.com",
                    'telefono': "3001234567",
                    'fecha_hora': fecha_hoy + timedelta(hours=4),
                    'mensaje': "Alistamiento para CDA",
                    'tipo_servicio': servicios[2].id,  # Alistamiento CDA
                    'motocicleta_id': moto.id,
                    'cliente_id': cliente.id,
                    'estado': 'Pendiente'
                }
            ]
            
            for cita_data in citas:
                cita = ReservaServicio(**cita_data)
                db.session.add(cita)
            
            db.session.commit()
            print("Citas de prueba creadas exitosamente")
            
        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")
            raise

if __name__ == "__main__":
    recreate_reservas()