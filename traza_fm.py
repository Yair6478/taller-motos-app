import traceback
import app as app_mod

flask_app = app_mod.app
flask_app.config["TESTING"] = True
flask_app.config["PROPAGATE_EXCEPTIONS"] = True

with flask_app.test_client() as client:
    with client.session_transaction() as sess:
        sess["_user_id"] = "8"
        sess["_fresh"] = True
    for r in ["/fm/motos-represadas", "/fm/recordatorios-whatsapp"]:
        try:
            resp = client.get(r, follow_redirects=False)
            print(f"{r} -> Status: {resp.status_code} | Bytes: {len(resp.data)}")
        except Exception:
            print(f"=== EXCEPCION EN {r} ===")
            traceback.print_exc()
