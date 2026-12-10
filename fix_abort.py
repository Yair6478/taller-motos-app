from pathlib import Path
import re

p = Path("app.py")
txt = p.read_text(encoding="utf-8")

if re.search(r"\bfrom\s+flask\s+import\b[^\n]*\babort\b", txt):
    print("abort ya estaba importado desde flask en app.py")
else:
    m = re.search(r"^(from\s+flask\s+import\s+)([^\n]+)$", txt, re.M)
    if m:
        inicio, imports = m.group(1), m.group(2).strip()
        if imports.endswith("("):
            txt = txt.replace(m.group(0), f"{inicio}{imports}\n    abort,", 1)
        else:
            txt = txt.replace(m.group(0), f"{inicio}{imports}, abort", 1)
        p.write_text(txt, encoding="utf-8")
        print("Se agrego abort al import de flask en app.py")
    else:
        txt = "from flask import abort\n" + txt
        p.write_text(txt, encoding="utf-8")
        print("Se agrego 'from flask import abort' al inicio de app.py")
