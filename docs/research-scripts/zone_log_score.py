"""Scores the forward zone log, written to docs/2026-11-28-forward-zone-log-protocol.md (frozen before any zone was logged).

  python zone_log_score.py selftest                       mechanics checked on made-up candles, no database
  python zone_log_score.py score <log.csv> [--db NAME]    fills the mech_* columns of every zone whose session is over and writes
                                                          <log>.placebo.csv (the four shifted copies of each zone)
  python zone_log_score.py summary <log.csv>              the judgement statistic; says how many tapped zones/sessions are still needed

Candles: stored 1-minute candles of the instrument, read from the database container with psql (read-only).
Implementation details the protocol leaves open, fixed here before any real zone: a minute that OPENS beyond the stop or beyond the 80%
level exits at its open; the first scored minute is the first one that opens after logged_at_ist; the session ends at the close of the
15:14 candle (15:15).
"""
import csv
import subprocess
import sys
from datetime import datetime, timedelta

import numpy as np

COST_BPS = 4.0
BOOK_FRACTION = 0.8
SHIFTS = (-200.0, -100.0, 100.0, 200.0)
BOOTSTRAP_DRAWS, BOOTSTRAP_SEED = 5000, 20261128
MIN_TAPPED, MIN_SESSIONS = 30, 20
COLUMNS = ["id", "logged_at_ist", "logged_late", "instrument", "direction", "timeframe", "zone_type", "zone_low", "zone_high", "stop",
           "target", "reason", "traded", "actual_entry", "actual_exit", "actual_pnl_points", "tapped_at", "mech_entry", "mech_exit",
           "mech_exit_reason", "mech_points", "mech_r"]


def score_zone(candles, direction, zone_low, zone_high, stop, target, logged_at):
    """candles: list of (open_time datetime IST, open, high, low, close) for the session, in order.
    Returns a dict: status NOT_TAPPED / INVALID / SCORED and, when scored, the entry, exit, reason, points, R, net R."""
    long = direction == "LONG"
    near = zone_high if long else zone_low
    book = None
    rows = [c for c in candles if c[0] > logged_at and c[0].hour * 60 + c[0].minute < 15 * 60 + 15]
    entry_i = None
    for i, (_, o, h, l, c) in enumerate(rows):
        if (l <= near) if long else (h >= near):
            entry_i = i
            break
    if entry_i is None:
        return {"status": "NOT_TAPPED"}
    t0, o0, h0, l0, c0 = rows[entry_i]
    entry = near if (o0 > near if long else o0 < near) else o0
    risk = (entry - stop) if long else (stop - entry)
    if risk <= 0 or (target <= entry if long else target >= entry):
        return {"status": "INVALID", "tapped_at": t0}
    book = entry + BOOK_FRACTION * (target - entry)
    exit_price = exit_reason = exit_t = None
    # entry minute: stop only (the order inside the minute is unknown)
    if (l0 <= stop) if long else (h0 >= stop):
        exit_price, exit_reason, exit_t = stop, "STOP", t0
    else:
        for (t, o, h, l, c) in rows[entry_i + 1:]:
            if (o <= stop) if long else (o >= stop):
                exit_price, exit_reason, exit_t = o, "STOP_GAP", t
            elif (l <= stop) if long else (h >= stop):
                exit_price, exit_reason, exit_t = stop, "STOP", t          # stop wins a minute that also reaches the book level
            elif (o >= book) if long else (o <= book):
                exit_price, exit_reason, exit_t = o, "BOOK_GAP", t
            elif (h >= book) if long else (l <= book):
                exit_price, exit_reason, exit_t = book, "BOOK", t
            if exit_price is not None:
                break
        if exit_price is None:
            exit_price, exit_reason, exit_t = rows[-1][4], "SESSION_END", rows[-1][0]
    points = (exit_price - entry) if long else (entry - exit_price)
    cost = COST_BPS / 1e4 * entry
    return {"status": "SCORED", "tapped_at": t0, "entry": entry, "exit": exit_price, "exit_time": exit_t, "reason": exit_reason,
            "points": points, "r": points / risk, "net_points": points - cost, "net_r": (points - cost) / risk}


def selftest():
    d = datetime(2026, 12, 1)
    T = lambda h, m: d.replace(hour=h, minute=m)
    mk = lambda rows: [(T(*t), o, h, l, c) for t, o, h, l, c in rows]
    logged = T(10, 0)
    # long zone 100-110, stop 95, target 150 => entry 110, book 142
    ok = mk([((10, 1), 120, 121, 119, 120), ((10, 2), 118, 118, 109, 112), ((10, 3), 112, 130, 111, 128), ((10, 4), 128, 145, 127, 144)])
    r = score_zone(ok, "LONG", 100, 110, 95, 150, logged)
    assert r["status"] == "SCORED" and r["entry"] == 110 and r["reason"] == "BOOK" and r["exit"] == 142 and abs(r["points"] - 32) < 1e-9, r
    assert abs(r["r"] - 32 / 15) < 1e-9
    # same minute reaches both the stop and the book level: the stop is taken
    both = mk([((10, 1), 112, 113, 109, 111), ((10, 2), 111, 150, 90, 100)])
    r = score_zone(both, "LONG", 100, 110, 95, 150, logged)
    assert r["reason"] == "STOP" and r["exit"] == 95 and r["points"] == -15, r
    # entry minute is checked for the stop only, even if it also spans the book level
    em = mk([((10, 1), 112, 150, 109, 149), ((10, 2), 149, 151, 148, 150)])
    r = score_zone(em, "LONG", 100, 110, 95, 150, logged)
    assert r["reason"] == "BOOK_GAP" and r["exit"] == 149, r  # not exited on the entry minute; the next minute opens beyond the book level
    # gap through the stop exits at the open
    gap = mk([((10, 1), 112, 113, 109, 111), ((10, 2), 90, 92, 88, 91)])
    r = score_zone(gap, "LONG", 100, 110, 95, 150, logged)
    assert r["reason"] == "STOP_GAP" and r["exit"] == 90, r
    # never tapped
    assert score_zone(mk([((10, 1), 120, 125, 119, 124)]), "LONG", 100, 110, 95, 150, logged)["status"] == "NOT_TAPPED"
    # the candle at or before logged_at is ignored
    assert score_zone(mk([((10, 0), 105, 106, 100, 104), ((10, 1), 120, 125, 119, 124)]), "LONG", 100, 110, 95, 150, logged)["status"] == "NOT_TAPPED"
    # invalid: stop above entry
    assert score_zone(ok, "LONG", 100, 110, 115, 150, logged)["status"] == "INVALID"
    # short mirror: zone 100-110, near edge 100, stop 105, target 50 => entry 100, book 60
    sh = mk([((10, 1), 90, 91, 89, 90), ((10, 2), 95, 101, 94, 96), ((10, 3), 96, 97, 55, 58)])
    r = score_zone(sh, "SHORT", 100, 110, 115, 50, logged)
    assert r["entry"] == 100 and r["reason"] == "BOOK" and r["exit"] == 60 and r["points"] == 40, r
    # session end at the 15:14 close
    end = mk([((10, 1), 112, 113, 109, 111), ((14, 59), 112, 113, 111, 112), ((15, 14), 112, 114, 111, 113), ((15, 15), 90, 91, 80, 85)])
    r = score_zone(end, "LONG", 100, 110, 95, 150, logged)
    assert r["reason"] == "SESSION_END" and r["exit"] == 113, r
    print("selftest passed (8 cases)")


def fetch_candles(db, instrument, day):
    sql = (f"COPY (select to_char(c.open_time at time zone 'Asia/Kolkata','YYYY-MM-DD HH24:MI'), c.open, c.high, c.low, c.close "
           f"from candles c join instruments i on i.id=c.instrument_id where i.symbol='{instrument}' and c.timeframe='1m' "
           f"and c.open_time >= '{day} 09:15+05:30' and c.open_time < '{day} 15:30+05:30' order by c.open_time) TO STDOUT WITH CSV")
    out = subprocess.run(["docker", "exec", db, "psql", "-U", "ai_quant_lab", "-d", "ai_quant_lab", "-c", sql],
                         capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.strip().splitlines():
        t, o, h, l, c = line.split(",")
        rows.append((datetime.strptime(t, "%Y-%m-%d %H:%M"), float(o), float(h), float(l), float(c)))
    return rows


def read_log(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def write_log(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in COLUMNS})


def score_file(path, db):
    rows = read_log(path)
    placebo = []
    now = datetime.now()
    for r in rows:
        if r.get("mech_exit_reason") or not r.get("id"):
            continue
        logged = datetime.strptime(r["logged_at_ist"], "%Y-%m-%d %H:%M")
        if now < logged.replace(hour=15, minute=30, second=0):
            continue                                       # session not over yet
        candles = fetch_candles(db, r["instrument"], logged.strftime("%Y-%m-%d"))
        args = (r["direction"], float(r["zone_low"]), float(r["zone_high"]), float(r["stop"]), float(r["target"]))
        res = score_zone(candles, *args, logged)
        if res["status"] == "SCORED":
            r.update(tapped_at=res["tapped_at"].strftime("%H:%M"), mech_entry=round(res["entry"], 2), mech_exit=round(res["exit"], 2),
                     mech_exit_reason=res["reason"], mech_points=round(res["net_points"], 2), mech_r=round(res["net_r"], 3))
        else:
            r.update(mech_exit_reason=res["status"], tapped_at=res.get("tapped_at").strftime("%H:%M") if res.get("tapped_at") else "")
        for s in SHIFTS:
            p = score_zone(candles, args[0], args[1] + s, args[2] + s, args[3] + s, args[4] + s, logged)
            placebo.append({"id": r["id"], "date": logged.strftime("%Y-%m-%d"), "shift": s, "status": p["status"],
                            "net_r": round(p["net_r"], 3) if p["status"] == "SCORED" else ""})
    write_log(path, rows)
    with open(path + ".placebo.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "date", "shift", "status", "net_r"])
        w.writeheader(); w.writerows(placebo)
    print(f"scored {sum(1 for r in rows if r.get('mech_exit_reason'))} zones; placebo rows {len(placebo)}")


def mulberry32(seed):
    state = [seed & 0xFFFFFFFF]

    def nxt():
        state[0] = (state[0] + 0x6D2B79F5) & 0xFFFFFFFF
        x = state[0]
        x = ((x ^ (x >> 15)) * (x | 1)) & 0xFFFFFFFF
        x ^= (x + (((x ^ (x >> 7)) * (x | 61)) & 0xFFFFFFFF)) & 0xFFFFFFFF
        return ((x ^ (x >> 14)) & 0xFFFFFFFF) / 4294967296
    return nxt


def summary(path):
    rows = [r for r in read_log(path) if r.get("id") and r.get("logged_late", "").lower() != "yes"]
    try:
        plc = read_log(path + ".placebo.csv")
    except FileNotFoundError:
        plc = []
    mine = [(r["logged_at_ist"][:10], float(r["mech_r"])) for r in rows if r.get("mech_r") not in ("", None)]
    notap = sum(1 for r in rows if r.get("mech_exit_reason") == "NOT_TAPPED")
    sessions = len({d for d, _ in mine})
    print(f"zones logged (not late) {len(rows)}; tapped and scored {len(mine)} from {sessions} sessions; not tapped {notap}")
    if len(mine) < MIN_TAPPED or sessions < MIN_SESSIONS:
        print(f"NOT YET JUDGED: needs at least {MIN_TAPPED} tapped zones from {MIN_SESSIONS} sessions "
              f"(have {len(mine)} and {sessions}). No result is read before then.")
        return
    ids = {r["id"] for r in rows if r.get("mech_r") not in ("", None)}
    pl = [(p["date"], float(p["net_r"])) for p in plc if p["id"] in ids and p["status"] == "SCORED"]
    days = sorted({d for d, _ in mine} | {d for d, _ in pl})
    by = {d: ([v for x, v in mine if x == d], [v for x, v in pl if x == d]) for d in days}

    def stat(pick):
        a = [v for d in pick for v in by[d][0]]; b = [v for d in pick for v in by[d][1]]
        return (np.mean(a) - np.mean(b)) if a and b else None
    point = stat(days)
    rnd = mulberry32(BOOTSTRAP_SEED); draws = []
    for _ in range(BOOTSTRAP_DRAWS):
        v = stat([days[int(rnd() * len(days))] for _ in days])
        if v is not None:
            draws.append(v)
    draws.sort()
    lo = draws[int(np.floor(0.025 * (len(draws) - 1)))]; hi = draws[int(np.ceil(0.975 * (len(draws) - 1)))]
    print(f"user zones mean net R {np.mean([v for _, v in mine]):+.3f} (n {len(mine)}); placebo mean {np.mean([v for _, v in pl]):+.3f} (n {len(pl)}); "
          f"difference {point:+.3f} R, 95% [{lo:+.3f}, {hi:+.3f}]")
    print("READS AS: zone choice adds something" if lo > 0 else "READS AS: no demonstrated difference (cannot tell yet; keep logging to 60)")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "selftest"
    if cmd == "selftest":
        selftest()
    elif cmd == "score":
        score_file(sys.argv[2], sys.argv[sys.argv.index("--db") + 1] if "--db" in sys.argv else "ai-quant-lab-db-v2")
    elif cmd == "summary":
        summary(sys.argv[2])
    else:
        print(__doc__)
