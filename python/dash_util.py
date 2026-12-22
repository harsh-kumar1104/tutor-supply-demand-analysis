"""Fills dashboard_template.html with data and writes one self-contained page."""
import json
def build(root, out, payload):
    t = (root / "dashboards" / "dashboard_template.html").read_text().replace("/*DATA*/", json.dumps(payload, separators=(",", ":"), default=lambda x: x.item() if hasattr(x, "item") else str(x)).replace("</", "<\\/")); (root / "dashboards" / out).write_text(t); print(f"{out} {len(t) / 1024:.0f} KB")
def cols(df): return {c: df[c].tolist() for c in df.columns}
