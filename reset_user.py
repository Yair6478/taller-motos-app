from app import app, db, Usuario

def reset_mecanico():
    with app.app_context():
        mecanico = Usuario.query.filter_by(nombre_usuario='mecanico').first()

        if mecanico:
            mecanico.set_password('mecanico123')
            db.session.commit()
            print("Contraseña del mecanico actualizada.")
        else:
            nuevo = Usuario(
                nombre_usuario='mecanico',
                rol='mecanico'
            )
            nuevo.set_password('mecanico123')
            db.session.add(nuevo)
            db.session.commit()
            print("Usuario mecanico creado.")

if __name__ == "__main__":
    reset_mecanico()