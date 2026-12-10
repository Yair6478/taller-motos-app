from app import app, db, Factura, DetalleRepuesto, OrdenTrabajo
from sqlalchemy import text
from datetime import datetime

def recreate_facturas():
    with app.app_context():
        try:
            # Eliminar las tablas existentes
            db.session.execute(text('DROP TABLE IF EXISTS detalles_repuesto CASCADE'))
            db.session.execute(text('DROP TABLE IF EXISTS facturas CASCADE'))
            db.session.commit()
            print("Tablas de facturas y detalles de repuestos eliminadas")

            # Crear las tablas nuevamente
            db.create_all()
            print("Tablas de facturas y detalles de repuestos creadas")

            # Obtener una orden de trabajo completada para crear una factura de prueba
            orden_completada = OrdenTrabajo.query.filter_by(estado='Completado').first()
            
            if orden_completada:
                # Crear factura de prueba
                factura = Factura(
                    numero_factura='FAC-2024-001',
                    fecha_emision=datetime.utcnow(),
                    orden_trabajo_id=orden_completada.id,
                    subtotal=250000.00,
                    iva=47500.00,
                    total=297500.00,
                    mano_obra=150000.00,
                    estado='Pendiente',
                    metodo_pago='Efectivo',
                    notas='Factura de prueba'
                )
                db.session.add(factura)
                db.session.flush()  # Para obtener el ID de la factura

                # Crear algunos detalles de repuestos de prueba
                detalles = [
                    {
                        'nombre_repuesto': 'Filtro de aceite',
                        'cantidad': 1,
                        'precio_unitario': 35000.00
                    },
                    {
                        'nombre_repuesto': 'Aceite motor',
                        'cantidad': 2,
                        'precio_unitario': 32500.00
                    }
                ]

                for detalle in detalles:
                    nuevo_detalle = DetalleRepuesto(
                        factura_id=factura.id,
                        **detalle
                    )
                    db.session.add(nuevo_detalle)

                db.session.commit()
                print("Factura de prueba y detalles creados exitosamente")
            else:
                print("No se encontraron órdenes de trabajo completadas para crear factura de prueba")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")

if __name__ == "__main__":
    recreate_facturas() 