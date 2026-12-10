from pathlib import Path
import py_compile

p = Path("app.py")
txt = p.read_text(encoding="utf-8")

viejo_login = """            if user.rol.lower() == 'admin':
                return redirect(url_for('admin_panel'))"""

nuevo_login = """            if user.rol and user.rol.lower() in ('admin', 'administrador'):
                return redirect(url_for('admin_panel'))"""

if viejo_login in txt:
    txt = txt.replace(viejo_login, nuevo_login, 1)

viejo_rol = """            allowed_roles = [r.lower() for r in roles]"""
nuevo_rol = """            allowed_roles = [r.lower() for r in roles]
            if 'admin' in allowed_roles and 'administrador' not in allowed_roles:
                allowed_roles.append('administrador')
            elif 'administrador' in allowed_roles and 'admin' not in allowed_roles:
                allowed_roles.append('admin')"""

if viejo_rol in txt:
    txt = txt.replace(viejo_rol, nuevo_rol, 1)

p.write_text(txt, encoding="utf-8")
py_compile.compile("app.py", doraise=True)
print("Login y control de rol 'administrador'/'admin' actualizados y compilados sin errores.")
