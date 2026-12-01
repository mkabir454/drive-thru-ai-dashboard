"""KPIs, MBT-vs-NIR relationship and error prioritisation (standard library only, Python 3.10+)."""
import csv
import json
import statistics as st
from collections import defaultdict


def pct(a, b):
    return 100 * a / b if b else 0.0


def kpis(rows):
    ai = [r for r in rows if r["ai"]]
    return {"orders": len(rows),
            "AR": pct(len(ai), len(rows)),
            "NIR": pct(sum(not r["int"] for r in ai), len(ai)),
            "MBT": st.mean(r["mbt"] for r in ai),
            "upsell": pct(sum(r["acc"] for r in ai), sum(r["off"] for r in ai))}


def group(rows, key):
    out = defaultdict(list)
    for r in rows:
        out[key(r)].append(r)
    return out


def main():
    with open("orders_synthetic.csv") as f:
        rows = [{"date": r["date"], "store": r["store"], "items": int(r["items"]),
                 "ai": int(r["ai_handled"]), "err": r["error_type"], "int": int(r["staff_intervened"]),
                 "mbt": float(r["menu_board_time_sec"]), "off": int(r["upsell_offered"]),
                 "acc": int(r["upsell_accepted"])} for r in csv.DictReader(f)]
    ai = [r for r in rows if r["ai"]]
    clean = [r for r in ai if not r["err"]]
    base_int = sum(r["int"] for r in clean) / len(clean)
    base_mbt = st.mean(r["mbt"] for r in clean)

    print("Overall:", {k: round(v, 1) for k, v in kpis(rows).items()})

    daily = [kpis(g) for g in group(rows, lambda r: (r["store"], r["date"])).values()]
    corr = st.correlation([d["MBT"] for d in daily], [d["NIR"] for d in daily])
    print(f"\nStore-day correlation, MBT vs NIR: r = {corr:.2f} (n = {len(daily)})")

    print("\nNIR by menu board time: all AI orders vs error-free AI orders")
    bands = [("under 60s", 0, 60), ("60-79s", 60, 80), ("80-99s", 80, 100), ("100s+", 100, 1e9)]
    for label, lo, hi in bands:
        a = [r for r in ai if lo <= r["mbt"] < hi]
        c = [r for r in clean if lo <= r["mbt"] < hi]
        print(f"  {label:10s} all {kpis(a)['NIR']:5.1f}% (n={len(a):5d})   "
              f"error-free {kpis(c)['NIR']:5.1f}% (n={len(c):5d})")

    print("\nError types, ranked by extra staff interventions vs error-free orders")
    ranked = []
    for name, g in group([r for r in ai if r["err"]], lambda r: r["err"]).items():
        extra = sum(r["int"] for r in g) - base_int * len(g)
        ranked.append((extra, name, len(g), pct(sum(r["int"] for r in g), len(g)),
                       st.mean(r["mbt"] for r in g) - base_mbt))
    for extra, name, n, rate, secs in sorted(ranked, reverse=True):
        print(f"  {name:17s} orders={n:5d} intervention={rate:5.1f}% "
              f"extra interventions={extra:6.0f} extra MBT={secs:5.1f}s")

    print("\nStores (lowest NIR first)")
    stores = sorted(group(rows, lambda r: r["store"]).items(), key=lambda s: kpis(s[1])["NIR"])
    for name, g in stores:
        k = kpis(g)
        errs = group([r for r in g if r["err"]], lambda r: r["err"])
        top = max(errs, key=lambda e: len(errs[e]))
        print(f"  {name}  NIR {k['NIR']:.1f}%  MBT {k['MBT']:.1f}s  top error: {top} ({len(errs[top])})")

    dates = sorted({r["date"] for r in rows})
    print("\nStore 07 NIR / menu mismatch rate, before and after day 22")
    for label, keep in (("before", lambda d: d < dates[21]), ("after", lambda d: d >= dates[21])):
        g = [r for r in ai if r["store"] == "Store 07" and keep(r["date"])]
        print(f"  {label}: NIR {kpis(g)['NIR']:.1f}%  mismatch {pct(sum(r['err']=='Menu mismatch' for r in g), len(g)):.1f}%")
    print(f"\nWorst day: ", min(((kpis(g)["NIR"], d) for d, g in group(rows, lambda r: r["date"]).items())))
    print(f"POS outage date {dates[30]}, Store 07 change date {dates[21]}")
    print("Upsell acceptance, clean vs problem orders:",
          round(pct(sum(r["acc"] for r in clean if not r["int"]), sum(r["off"] for r in clean if not r["int"])), 1),
          round(pct(sum(r["acc"] for r in ai if r["err"] or r["int"]), sum(r["off"] for r in ai if r["err"] or r["int"])), 1))

    data = [[dates.index(r["date"]), int(r["store"][-2:]), r["ai"], r["err"], r["int"],
             r["mbt"], r["off"], r["acc"]] for r in rows]
    codes = ["", "ASR error", "Menu mismatch", "Modifier mapping", "POS injection"]
    for d in data:
        d[3] = codes.index(d[3])
    with open("dashboard_template.html") as f:
        html = f.read()
    html = html.replace("__DATA__", json.dumps({"dates": dates, "errors": codes, "rows": data},
                                               separators=(",", ":")))
    with open("dashboard.html", "w") as f:
        f.write(html)
    print("\nWrote dashboard.html")


if __name__ == "__main__":
    main()
