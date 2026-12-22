"""Small helper: run a query through psql and return a DataFrame."""
import io, os, subprocess
import pandas as pd
def query(sql: str) -> pd.DataFrame:
    r = subprocess.run(["psql", "-X", "-q", "--csv", "-v", "ON_ERROR_STOP=1", "-d", os.environ.get("PGDATABASE", "tutor_supply"), "-c", sql],
                       text=True, capture_output=True, env={**os.environ, "PGOPTIONS": "-c timezone=UTC"})
    if r.returncode: raise SystemExit(r.stderr)
    return pd.read_csv(io.StringIO(r.stdout))
