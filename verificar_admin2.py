from app import app, db, Usuario
from werkzeug.security import generate_password_hash, check_password_hash

with app.app_context():
    u = Usuario.query.filter_by(nombre_usuario="admin2").first()
    if not u:
        print("NO EXISTE 'admin2' en la tabla usuarios.")
    else:
        print("Encontrado:", u.id, repr(u.nombre_usuario), u.rol, u.nombre_completo)
        print("Hash actual:", u.password_hash)
        print("Coincide con Admin2026*:", check_password_hash(u.password_hash, "Admin2026*"))
