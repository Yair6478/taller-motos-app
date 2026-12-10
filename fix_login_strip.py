from pathlib import Path
import py_compile

p = Path("app.py")
txt = p.read_text(encoding="utf-8")

viejo = """        nombre_usuario = request.form.get('nombre_usuario')
        password = request.form.get('password')
        
        print(f"Intento de login - Usuario: {nombre_usuario}")"""

nuevo = """        nombre_usuario = (request.form.get('nombre_usuario') or '').strip()
        password = request.form.get('password') or ''
        
        print(f"Intento de login - Usuario: {nombre_usuario!r}")"""

if viejo in txt:
    p.write_text(txt.replace(viejo, nuevo, 1), encoding="utf-8")
    py_compile.compile("app.py", doraise=True)
    print("login() actualizado con .strip() y compilado sin errores.")
else:
    print("No se encontro el bloque exacto en app.py.")
