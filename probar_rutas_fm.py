import re
import app as app_mod

flask_app = app_mod.app
flask_app.config["TESTING"] = True

src = open("app.py", encoding="utf-8").read()
for fn in ("fm_motos_represadas", "fm_recordatorios_whatsapp"):
    m = re.search(rf"(@app\.route[^\n]*\n(?:@[^\n]+\n)*def {fn}\(.*?\n.*?(?=\n@app\.route|\ndef |\Z))", src, re.S)
    print(f"=== DEFINICION {fn} ===")
    print(m.group(1)[:1500] if m else "No encontrada en app.py")

with flask_app.test_client() as client:
    with client.session_transaction() as sess:
        sess["_user_id"] = "8"
        sess["_fresh"] = True
    for fn in ("fm_motos_represadas", "fm_recordatorios_whatsapp"):
        try:
            url = flask_app.url_for(fn)
            resp = client.get(url, follow_redirects=False)
            print(f"=== GET {fn} ({url}) -> Status: {resp.status_code} ===")
            if resp.status_code >= 500:
                print(resp.get_data(as_text=True)[:1500])
        except Exception as e:
            print(f"=== ERROR en {fn}: {type(e).__name__}: {e} ===")
