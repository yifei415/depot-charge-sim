"""Minute-by-minute electric bus depot simulation. Times are minutes from shift start."""
import argparse
import csv
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Visit:
    bus: str
    arrival: int
    departure: int
    energy_kwh: float
    max_kw: float


def read_visits(path):
    with open(path, newline="", encoding="utf-8") as source:
        visits = []
        for row in csv.DictReader(source):
            visits.append(Visit(row["bus"], int(row["arrival"]), int(row["departure"]),
                                float(row["energy_kwh"]), float(row["max_kw"])))
        return visits


def simulate(visits, cap_kw, policy):
    """Allocate grid power per minute. Returns remaining demand and the load trace."""
    if policy not in {"fifo", "deadline"}:
        raise ValueError("policy must be fifo or deadline")
    if not math.isfinite(cap_kw) or cap_kw <= 0:
        raise ValueError("cap_kw must be finite and positive")

    remaining = {}
    for visit in visits:
        if not visit.bus or visit.bus in remaining:
            raise ValueError("each visit needs a unique bus identifier")
        if not 0 <= visit.arrival < visit.departure:
            raise ValueError("invalid arrival or departure")
        if not math.isfinite(visit.energy_kwh) or visit.energy_kwh < 0:
            raise ValueError("invalid energy demand")
        if not math.isfinite(visit.max_kw) or visit.max_kw <= 0:
            raise ValueError("invalid charger rating")
        remaining[visit.bus] = visit.energy_kwh

    def priority(visit):
        if policy == "fifo":
            return visit.arrival, visit.bus
        return visit.departure, visit.arrival, visit.bus

    ordered = sorted(visits, key=priority)
    trace = []
    for minute in range(max((v.departure for v in visits), default=0)):
        available = cap_kw
        for visit in ordered:
            if visit.arrival <= minute < visit.departure:
                power = min(available, visit.max_kw, remaining[visit.bus] * 60)
                remaining[visit.bus] = max(0.0, remaining[visit.bus] - power / 60)
                available -= power
                if available <= 0:
                    break
        trace.append(cap_kw - available)
    return remaining, trace


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("schedule", type=Path)
    parser.add_argument("--cap-kw", type=float, default=60)
    parser.add_argument("--trace", type=Path, help="write per-minute power for both policies")
    args = parser.parse_args()
    visits = read_visits(args.schedule)
    traces = {}
    for policy in ("fifo", "deadline"):
        remaining, trace = simulate(visits, args.cap_kw, policy)
        traces[policy] = trace
        short = [bus for bus, energy in remaining.items() if energy > 1e-8]
        print(f"{policy}: {len(visits)-len(short)}/{len(visits)} ready, "
              f"{sum(remaining.values()):.2f} kWh unmet, "
              f"{max(trace, default=0):.1f} kW peak")
        for bus in short:
            print(f"  {bus} needs {remaining[bus]:.2f} more kWh at departure")
    if args.trace:
        with args.trace.open("w", newline="", encoding="utf-8") as target:
            writer = csv.writer(target)
            writer.writerow(["minute", "fifo_kw", "deadline_kw"])
            for minute, powers in enumerate(zip(traces["fifo"], traces["deadline"])):
                writer.writerow([minute, *powers])


if __name__ == "__main__":
    main()
