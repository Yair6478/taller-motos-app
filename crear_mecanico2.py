from app import app, db, Usuario

with app.app_context():

    usuario_existente = Usuario.query.filter_by(
        nombre_usuario='mecanico2'
    ).first()

    if usuario_existente:
        print('El usuario mecanico2 ya existe.')
    else:
        mecanico2 = Usuario(
            nombre_usuario='mecanico2',
            rol='mecanico'
        )

        mecanico2.set_password('Mecanico2026')

        db.session.add(mecanico2)
        db.session.commit()

        print('Mecánico 2 creado correctamente.')
        print('Usuario: mecanico2')
        print('Contraseña: Mecanico2026')