"""Generate compact portfolio_rankings.csv beside all_combinations.csv."""
import csv
from pathlib import Path
import sys
import math

source = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("all_combinations.csv")
target = source.with_name("portfolio_rankings.csv")
fields = ["Portfolio ID","Period","Sector","Cap","Variable","Ranking","RankGain","RankReturn","Dollar Gain Rank","Percentage Gain Rank","Dollar Loss Rank","Percentage Loss Rank"]
with source.open(encoding="utf-8-sig", newline="") as f:
    rows = []
    for r in csv.DictReader(f):
        if r.get("Status") != "Valid":
            continue
        try:
            pid = int(r["Portfolio ID"])
            gain = float(r["Total"]) - float(r["Starting capital"])
            ret = float(r["Return on Cost Basis"])
        except (ValueError, KeyError, TypeError):
            continue
        if not (math.isfinite(gain) and math.isfinite(ret)):
            continue
        row = {k:r[k] for k in fields[:6]}
        row.update(RankGain=gain, RankReturn=ret)
        rows.append(row)
for pos, key in enumerate(fields[8:]):
    metric = fields[6 + pos % 2]
    loss = pos >= 2
    qualifying = [r for r in rows if (r[metric] < 0 if loss else r[metric] > 0)]
    qualifying.sort(key=lambda r: (r[metric] if loss else -r[metric], int(r["Portfolio ID"])))
    for n, row in enumerate(qualifying, 1):
        row[key] = n
temp = target.with_suffix(".tmp")
with temp.open("w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
temp.replace(target)
print(f"Generated {target} with {len(rows)} valid portfolios.")
