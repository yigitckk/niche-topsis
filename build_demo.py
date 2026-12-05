"""Inline results/demo_data.json into the demo template.

    python build_demo.py [OUT_HTML]   # default: demo/index.html
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).parent
data = json.loads((ROOT / "results" / "demo_data.json").read_text())
html = (ROOT / "demo" / "index.template.html").read_text()
out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "demo" / "index.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(html.replace("__DATA__", json.dumps(data, ensure_ascii=False, separators=(",", ":"))))
print(f"wrote {out} ({out.stat().st_size:,} bytes)")
