from app import app, db, Servicio, OrdenTrabajo
from sqlalchemy import text

def eliminar_servicios_adicionales():
    with app.app_context():
        try:
            # Eliminar todas las relaciones de servicios adicionales
            db.session.execute(text('DELETE FROM servicios_adicionales_orden'))
            db.session.commit()
            print("Relaciones de servicios adicionales eliminadas")

            # Eliminar todos los servicios marcados como adicionales
            servicios_adicionales = Servicio.query.filter_by(es_adicional=True).all()
            for servicio in servicios_adicionales:
                db.session.delete(servicio)
            
            db.session.commit()
            print(f"Se eliminaron {len(servicios_adicionales)} servicios adicionales")

            # Verificar los servicios principales
            servicios_principales = [
                {
                    'nombre': 'Mantenimiento Preventivo',
                    'codigo': 'MP',
                    'descripcion': 'Servicio completo de mantenimiento preventivo incluyendo cambio de aceite, filtros y revisión general',
                    'precio': 150000.00,
                    'es_adicional': False
                },
                {
                    'nombre': 'Reparación',
                    'codigo': 'REP',
                    'descripcion': 'Servicio de reparación general de la motocicleta',
                    'precio': 200000.00,
                    'es_adicional': False
                },
                {
                    'nombre': 'Alistamiento CDA',
                    'codigo': 'CDA',
                    'descripcion': 'Preparación y revisión para el Certificado de Diagnóstico Automotor',
                    'precio': 80000.00,
                    'es_adicional': False
                },
                {
                    'nombre': 'Reparaciones Eléctricas',
                    'codigo': 'RE',
                    'descripcion': 'Diagnóstico y reparación de sistemas eléctricos',
                    'precio': 120000.00,
                    'es_adicional': False
                }
            ]
            
            # Actualizar servicios principales
            for servicio_data in servicios_principales:
                servicio = Servicio.query.filter_by(codigo=servicio_data['codigo']).first()
                if servicio:
                    # Actualizar servicio existente
                    for key, value in servicio_data.items():
                        setattr(servicio, key, value)
                else:
                    # Crear nuevo servicio
                    servicio = Servicio(**servicio_data)
                    db.session.add(servicio)
            
            db.session.commit()
            print("Servicios principales actualizados exitosamente")

        except Exception as e:
            db.session.rollback()
            print(f"Error: {str(e)}")
            raise e

if __name__ == '__main__':
    eliminar_servicios_adicionales() 