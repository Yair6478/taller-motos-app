from app import app, db, OrdenTrabajo, Servicio, Usuario, ReservaServicio
from datetime import datetime
from sqlalchemy import text

def recreate_ordenes():
    with app.app_context():
        try:
            # Eliminar tablas existentes
            db.session.execute(text('DROP TABLE IF EXISTS servicios_adicionales_orden CASCADE'))
            db.session.execute(text('DROP TABLE IF EXISTS ordenes_trabajo CASCADE'))
            db.session.commit()
            print("Tablas eliminadas correctamente")

            # Crear tablas nuevamente
            db.create_all()
            print("Tablas creadas correctamente")

            # Buscar un mecánico y una reserva pendiente para crear una orden de prueba
            mecanico = Usuario.query.filter_by(rol='mecanico').first()
            reserva = ReservaServicio.query.filter_by(estado='Pendiente').first()

            if mecanico and reserva:
                # Crear una orden de trabajo
                orden = OrdenTrabajo(
                    reserva_servicio_id=reserva.id,
                    mecanico_id=mecanico.id,
                    diagnostico='Diagnóstico inicial de prueba',
                    estado='Pendiente',
                    fecha_inicio=datetime.now()
                )
                db.session.add(orden)
                db.session.flush()

                # Agregar algunos servicios adicionales de prueba
                servicios = Servicio.query.all()
                if servicios:
                    # Agregar el primer servicio como adicional
                    orden.servicios_adicionales.append(servicios[0])
                    print(f"Agregado servicio adicional: {servicios[0].nombre}")

                db.session.commit()
                print("Orden de trabajo creada con éxito")
                
                # Verificar los servicios adicionales
                orden_verificacion = OrdenTrabajo.query.get(orden.id)
                print(f"Servicios adicionales en la orden: {[s.nombre for s in orden_verificacion.servicios_adicionales]}")
            else:
                print("No se encontró mecánico o reserva pendiente")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    recreate_ordenes() 