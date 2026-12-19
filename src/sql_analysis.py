"""SQL component: load criteria/sites/scores into SQLite and run sql/*.sql.

The database is built fresh from the published weights and the companion
criterion scores (results/suitability_scores.csv), each query file in sql/
is executed in filename order, and every result set is saved to
results/sql_<name>.csv plus a combined results/sql_outputs.txt.
"""
import csv
import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from published_data import SITES

ROOT = Path(__file__).resolve().parent.parent


def build_db():
    db_path = ROOT / "results" / "suitability.db"
    if db_path.exists():
        db_path.unlink()
    con = sqlite3.connect(db_path)
    con.executescript((ROOT / "sql" / "01_schema.sql").read_text())
    for name, s in SITES.items():
        con.execute("INSERT INTO sites VALUES (?, ?, ?, ?)",
                    (name, s["lga"], s["latitude"], s["longitude"]))
    with open(ROOT / "results" / "suitability_scores.csv") as fh:
        for row in csv.DictReader(fh):
            con.execute("INSERT INTO criteria VALUES (?, ?)",
                        (row["criterion"], float(row["published_weight_pct"])))
            for site, key in [("Aiba", "aiba_score"),
                              ("Okinni", "okinni_score")]:
                con.execute("INSERT INTO criterion_scores VALUES (?, ?, ?, ?)",
                            (site, row["criterion"], float(row[key]),
                             row["basis"]))
    with open(ROOT / "results" / "nasa_power_climatology.csv") as fh:
        for row in csv.DictReader(fh):
            con.execute("INSERT INTO climate VALUES (?, ?, ?, ?)",
                        (row["site"], row["parameter"], row["month"],
                         float(row["value"])))
    con.commit()
    return con


def main():
    con = build_db()
    combined = []
    for sql_file in sorted((ROOT / "sql").glob("*.sql")):
        if sql_file.name.startswith("01_"):
            continue  # schema, already applied
        query = sql_file.read_text()
        cur = con.execute(query)
        cols = [d[0] for d in cur.description]
        rows = cur.fetchall()
        out = ROOT / "results" / f"sql_{sql_file.stem}.csv"
        with open(out, "w", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(cols)
            writer.writerows(rows)
        combined.append(f"== {sql_file.name} ==\n{query.strip()}\n")
        combined.append(" | ".join(cols))
        combined += [" | ".join(str(v) for v in r) for r in rows]
        combined.append("")
        print(f"{sql_file.name}: {len(rows)} rows -> {out.name}")
    (ROOT / "results" / "sql_outputs.txt").write_text("\n".join(combined))
    con.close()
    print("Wrote results/sql_outputs.txt")


if __name__ == "__main__":
    main()
