import json
import sys
from pathlib import Path
from typing import Optional

# Checking if file is valid JSON and contains the expected fields
def load_data(file_path: str) -> dict:
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Data file not found: {file_path}")
    if not path.is_file():
        raise ValueError(f"Path is not a file: {file_path}")
 
    with open(path, "r", encoding="utf-8") as fh:
        try:
            raw = json.load(fh)
        except json.JSONDecodeError as exc:
            raise ValueError(f"File is not valid JSON: {exc}") from exc
 
    if not isinstance(raw, dict):
        raise ValueError("Expected a JSON object at the top level of the data file.")
 
    required_fields = {"drv", "time", "qs", "del", "pb"}
    missing = required_fields - raw.keys()
    if missing:
        raise ValueError(f"Data file is missing expected fields: {missing}")
 
    # Verify all lists are the same length
    lengths = {k: len(v) for k, v in raw.items() if isinstance(v, list)}
    unique_lengths = set(lengths.values())
    if len(unique_lengths) != 1:
        raise ValueError(
            f"Data arrays have inconsistent lengths: {unique_lengths}. "
            "The file may be malformed."
        )
 
    return raw
 
def coerce_float(value) -> Optional[float]:
    if value is None or value == "None":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None
 
 
def to_records(data: dict) -> list[dict]:
    n = len(data["drv"])
    keys = list(data.keys())
    return [
        {k: data[k][i] for k in keys}
        for i in range(n)
    ]
 
 
def is_valid_lap(record: dict) -> bool:
    lap_time = coerce_float(record.get("time"))
    if lap_time is None:
        return False
    if record.get("del") is True:
        return False
    if record.get("pb") is not True:
        return False
    return True
 
 
def best_lap_in_session(records: list[dict], driver: str, session: str) -> Optional[float]:
    times = [
        coerce_float(r["time"])
        for r in records
        if r["drv"] == driver
        and r["qs"] == session
        and is_valid_lap(r)
    ]
    valid = [t for t in times if t is not None]
    return min(valid) if valid else None
 
 
def format_lap_time(seconds: Optional[float]) -> str:
    if seconds is None:
        return "No time set"
    minutes = int(seconds) // 60
    secs = seconds - minutes * 60
    return f"{minutes}:{secs:06.3f}"
 
 
def derive_qualifying_position(records: list[dict]) -> dict[str, int]:
    # Gather all drivers and the furthest session they reached
    all_drivers: set[str] = set(r["drv"] for r in records)
 
    q3_drivers = {r["drv"] for r in records if r["qs"] == "Q3"}
    q2_drivers = {r["drv"] for r in records if r["qs"] == "Q2"} - q3_drivers
    q1_drivers = all_drivers - q3_drivers - q2_drivers
 
    positions: dict[str, int] = {}
 
    def rank_group(drivers: set[str], session: str, start_pos: int) -> int:
        session_times = {
            drv: best_lap_in_session(records, drv, session)
            for drv in drivers
        }
        ordered = sorted(
            session_times.items(),
            key=lambda item: (item[1] is None, item[1] or 0, item[0]),
        )
        next_pos = start_pos
        for drv, _ in ordered:
            positions[drv] = next_pos
            next_pos += 1
        return next_pos

    next_pos = 1
    next_pos = rank_group(q3_drivers, "Q3", next_pos)
    next_pos = rank_group(q2_drivers, "Q2", next_pos)
    rank_group(q1_drivers, "Q1", next_pos)
 
    return positions

SESSIONS = ("Q1", "Q2", "Q3")
 
def print_driver_report(driver: str, records: list[dict], positions: dict[str, int]) -> None:
    session_bests: dict[str, Optional[float]] = {
        s: best_lap_in_session(records, driver, s)
        for s in SESSIONS
    }
 
    pos = positions.get(driver)
    pos_str = f"P{pos}" if pos is not None else "Unknown"
 
    # See how far the driver progressed
    reached = [s for s in SESSIONS if any(r["drv"] == driver and r["qs"] == s for r in records)]
    furthest = reached[-1] if reached else None
 
    print()
    print(f"  Driver : {driver}")
    for session in SESSIONS:
        lap_str = format_lap_time(session_bests[session])
        if session not in reached:
            note = " (did not participate)"
        elif session_bests[session] is None:
            note = " (no valid time)"
        else:
            note = ""
        print(f"  {session} best : {lap_str}{note}")
    print(f"  Final grid position : {pos_str}")
    if furthest:
        print(f"  Progressed through  : {furthest}")
    print()

def normalise_driver(raw: str) -> str:
    return raw.strip().upper()
 
 
def prompt_for_driver(known_drivers: set[str]) -> Optional[str]:
    drivers_sorted = ", ".join(sorted(known_drivers))
    print(f"\n  Available drivers: {drivers_sorted}")
    raw = input("  Enter driver code (or 'q' to quit): ")
    code = normalise_driver(raw)
    if code in ("Q", "QUIT", "EXIT"):
        return None
    return code

DEFAULT_DATA_FILE = "session_laptimes.json"
 
def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
 
    if argv:
        data_file = argv[0]
    else:
        script_dir = Path(__file__).parent
        candidates = [
            script_dir / DEFAULT_DATA_FILE,
            Path.cwd() / DEFAULT_DATA_FILE,
        ]
        data_file = next((str(p) for p in candidates if p.exists()), DEFAULT_DATA_FILE)
 
    # Loads data and handles anything that goes wrong
    try:
        raw_data = load_data(data_file)
    except FileNotFoundError as exc:
        print(f"\n  Error: {exc}")
        print(f"  Usage: python qualifying.py [path/to/session_laptimes.json]")
        return 1
    except ValueError as exc:
        print(f"\n  Error loading data file: {exc}")
        return 1
 
    records = to_records(raw_data)
    known_drivers: set[str] = {r["drv"] for r in records}
 
    # Compute qualifying positions once
    positions = derive_qualifying_position(records)
 
    # Loop with user input
    print("\n" + "=" * 42)
    print("  F1 Australian GP 2026 — Qualifying")
    print("=" * 42)
 
    while True:
        driver = prompt_for_driver(known_drivers)
        if driver is None:
            print("  Goodbye.\n")
            break
        if not driver:
            print("  Please enter a driver code.")
            continue
        if driver not in known_drivers:
            close = [d for d in known_drivers if d.startswith(driver[:2])]
            hint = f"  Did you mean: {', '.join(sorted(close))}?" if close else ""
            print(f"  Unknown driver code '{driver}'.{' ' + hint if hint else ''}")
            continue
        print("\n" + "-" * 42)
        print_driver_report(driver, records, positions)
        print("-" * 42)
 
    return 0
 
 
if __name__ == "__main__":
    sys.exit(main())
