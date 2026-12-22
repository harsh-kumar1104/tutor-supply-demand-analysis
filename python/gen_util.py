"""Helpers for writing deliberately messy exports. Every planted defect is counted."""
import csv, gzip
from pathlib import Path
class Exporter:
    def __init__(self, root, rng):
        self.raw = Path(root) / "data" / "raw"; self.raw.mkdir(parents=True, exist_ok=True); self.dd = Path(root) / "data" / "data_dictionary"; self.dd.mkdir(parents=True, exist_ok=True)
        self.rng, self.defects = rng, {}
    def hit(self, name, k=1): self.defects[name] = self.defects.get(name, 0) + k
    def chance(self, p, name=None):
        ok = self.rng.random() < p
        if ok and name: self.hit(name)
        return ok
    def variant(self, v, table, rate): return str(self.rng.choice(table[v])) if v in table and self.rng.random() < rate else v
    def duplicate(self, rows, rate, name):
        for i in sorted(self.rng.choice(len(rows), size=int(rate * len(rows)), replace=False), reverse=True): rows.insert(i + 1, list(rows[i])); self.hit(name)
    def write(self, name, header, rows, gz=False):
        rows = [["" if c is None else c for c in r] for r in rows]; p = self.raw / (name + (".csv.gz" if gz else ".csv"))
        if gz:
            import io
            b = io.StringIO(); w = csv.writer(b, lineterminator="\n"); w.writerow(header); w.writerows(rows)
            with open(p, "wb") as fh, gzip.GzipFile(fileobj=fh, mode="wb", mtime=0, filename="") as z: z.write(b.getvalue().encode())
            (self.raw / "samples").mkdir(exist_ok=True); p2 = self.raw / "samples" / f"{name}_first_200_rows.csv"
            with open(p2, "w", newline="") as fh: w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows[:200])
        else:
            with open(p, "w", newline="") as fh: w = csv.writer(fh, lineterminator="\n"); w.writerow(header); w.writerows(rows)
        print(f"{p.name:32s}{len(rows):>9,} rows  {p.stat().st_size / 1024:>7,.0f} KB")
    def save_defects(self):
        with open(self.dd / "injected_defects.csv", "w", newline="") as fh: w = csv.writer(fh, lineterminator="\n"); w.writerow(["defect", "rows_injected"]); w.writerows(sorted(self.defects.items()))
