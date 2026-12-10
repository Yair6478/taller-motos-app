from pathlib import Path
import re

txt = Path("app.py").read_text(encoding="utf-8")
for m in re.finditer(r"def\s+\w*orden\w*\s*\([^)]*\)\s*:", txt, re.I):
    start = m.start()
    line_no = txt[:start].count("\n") + 1
    snippet = txt[start:start + 1800]
    print(f"=== Línea {line_no}: {m.group(0)} ===")
    print(snippet)
    print("-" * 50)
