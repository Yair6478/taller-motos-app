from app import app, db, Usuario
from werkzeug.security import generate_password_hash

with app.app_context():
    usuario_login = "admin2"
    if not Usuario.query.filter_by(nombre_usuario=usuario_login).first():
        nuevo_admin = Usuario(
            nombre_usuario=usuario_login,
            password_hash=generate_password_hash("Admin2026*"),
            rol="administrador",
            nombre_completo="Administrador 2"
        )
        db.session.add(nuevo_admin)
        db.session.commit()
        print("Segundo administrador creado correctamente: usuario 'admin2' con rol 'administrador'.")
    else:
        print("El usuario 'admin2' ya existe.")
