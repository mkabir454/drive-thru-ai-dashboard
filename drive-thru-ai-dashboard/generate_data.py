"""Create SYNTHETIC drive-thru order data. No real company, store or customer data."""
import csv
import random
from datetime import date, timedelta

random.seed(7)
STORES = [f"Store {i:02d}" for i in range(1, 11)]
START = date(2026, 9, 7)          # a Monday
DAYS = 42
ERRORS = ["ASR error", "Menu mismatch", "Modifier mapping", "POS injection"]
# (extra seconds at the menu board, chance staff must step in)
IMPACT = {"ASR error": (28, 0.45), "Menu mismatch": (22, 0.55),
          "Modifier mapping": (18, 0.35), "POS injection": (35, 0.80)}


def error_rates(store, day):
    """Assumed problems deliberately built into the simulation."""
    r = {"ASR error": 0.040, "Menu mismatch": 0.020,
         "Modifier mapping": 0.035, "POS injection": 0.008}
    if store == "Store 04":                     # noisy roadside location
        r["ASR error"] = 0.17
    if store == "Store 07" and day >= 21:       # menu update not synced
        r["Menu mismatch"] = 0.16
    if day == 30:                               # one-day POS outage
        r["POS injection"] = 0.20
    return r


def main():
    rows = []
    for d in range(DAYS):
        day = START + timedelta(days=d)
        for store in STORES:
            for _ in range(random.randint(55, 85)):
                hour = random.choices(range(10, 22),
                                      [4, 9, 11, 7, 4, 4, 6, 10, 10, 7, 5, 3])[0]
                peak = hour in (11, 12, 13, 17, 18, 19)
                items = random.choices([1, 2, 3, 4, 5, 6], [20, 30, 24, 14, 8, 4])[0]
                ai = random.random() < 0.94
                error = ""
                if ai:
                    x, total = random.random(), 0.0
                    for name, p in error_rates(store, d).items():
                        total += p
                        if x < total:
                            error = name
                            break
                mbt = random.gauss(42 + 9 * items + (6 if peak else 0), 12)
                intervened = 0
                if ai:
                    chance = 0.06
                    if error:
                        mbt += random.gauss(IMPACT[error][0], 8)
                        chance = IMPACT[error][1]
                    intervened = int(random.random() < chance)
                    if intervened:
                        mbt += random.gauss(15, 6)
                offered = int(ai and random.random() < 0.80)
                accepted = int(offered and random.random() <
                               (0.10 if error or intervened else 0.24))
                rows.append([f"ORD-{len(rows) + 1:06d}", day.isoformat(), store, hour, items,
                             int(ai), error, intervened, round(max(20, mbt), 1), offered, accepted])
    with open("orders_synthetic.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["order_id", "date", "store", "hour", "items", "ai_handled", "error_type",
                    "staff_intervened", "menu_board_time_sec", "upsell_offered", "upsell_accepted"])
        w.writerows(rows)
    print(f"Wrote {len(rows):,} synthetic orders to orders_synthetic.csv")


if __name__ == "__main__":
    main()
