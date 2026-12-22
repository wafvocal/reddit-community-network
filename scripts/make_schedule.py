"""Date the revision plan: docs/schedule_tasks.csv -> docs/schedule.csv.

Edit the task list (hours, order, days) in ``docs/schedule_tasks.csv``
and rerun. ``--start`` moves the plan; ``--hours-per-day`` repacks the
tasks into days of that length, in their listed order, so the end date
shows what a faster or slower pace buys.

    python scripts/make_schedule.py --start 2027-01-04 --hours-per-day 8
"""

import argparse
import csv
import datetime as dt
from pathlib import Path

DOCS = Path(__file__).resolve().parent.parent / "docs"
HOLIDAYS = {dt.date(2027, 2, 25)}  # EDSA anniversary (PH)


def working_days(start):
    """Yield Monday-to-Friday dates from ``start``, skipping holidays."""
    day = start
    while True:
        if day.weekday() < 5 and day not in HOLIDAYS:
            yield day
        day += dt.timedelta(days=1)


def repack(tasks, hours_per_day):
    """Pack tasks, in order, into days of ``hours_per_day``.

    A task that does not fit is split, and its remainder starts the
    next day, so no hours are wasted at the end of a day.
    """
    packed, day, used = [], 1, 0.0
    for task in tasks:
        left = float(task["hours"])
        parts = []
        while left > 1e-9:
            room = hours_per_day - used
            if room <= 1e-9:
                day, used = day + 1, 0.0
                continue
            take = min(left, room)
            parts.append({**task, "day": day, "hours": f"{take:g}"})
            used += take
            left -= take
        if len(parts) > 1:
            for i, part in enumerate(parts, 1):
                part["task"] = f"{task['task']} ({i}/{len(parts)})"
        packed.extend(parts)
    return packed


def main():
    """Read the task list, date it and write the schedule."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2027-01-04")
    parser.add_argument(
        "--hours-per-day",
        type=float,
        default=None,
        help="repack tasks; default keeps listed days",
    )
    args = parser.parse_args()

    with (DOCS / "schedule_tasks.csv").open(encoding="utf-8") as handle:
        tasks = list(csv.DictReader(handle))
    if args.hours_per_day:
        tasks = repack(tasks, args.hours_per_day)

    n_days = max(int(t["day"]) for t in tasks)
    calendar = working_days(dt.date.fromisoformat(args.start))
    dates = [next(calendar) for _ in range(n_days)]

    with (DOCS / "schedule.csv").open(
        "w", newline="", encoding="utf-8"
    ) as handle:
        out = csv.writer(handle)
        out.writerow(
            ["day", "date", "phase", "task", "hours", "output", "done"]
        )
        for t in tasks:
            date = dates[int(t["day"]) - 1].isoformat()
            out.writerow(
                [
                    t["day"],
                    date,
                    t["phase"],
                    t["task"],
                    t["hours"],
                    t["output"],
                    "",
                ]
            )
    total = sum(float(t["hours"]) for t in tasks)
    print(
        f"{len(tasks)} tasks, {n_days} days, {total:g} hours, "
        f"{dates[0]} to {dates[-1]}"
    )


if __name__ == "__main__":
    main()
