"""Compare one post to earlier snapshots from the same series. No network access."""
import argparse
import csv
from datetime import datetime, timedelta
from pathlib import Path
from statistics import median


def timestamp(value):
    if not value:
        raise ValueError("Missing timestamp")
    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if dt.utcoffset() is None:
        raise ValueError("Use timestamps with a UTC offset")
    return dt


def compare(rows):
    """First row is the candidate. Take the closest eligible snapshot per prior post."""
    if not rows:
        raise ValueError("Supply a candidate in the first data row")
    target = rows[0]
    matched = {}
    for index, row in enumerate(rows):
        keys = ("platform", "account", "format", "metric", "url")
        if not all((row.get(key) or "").strip() for key in keys):
            raise ValueError("Missing platform, account, format, metric or url")
        if any(row[key] != target[key] for key in keys[:-1]):
            continue
        if index and row["url"] == target["url"]:
            continue
        if not row.get("count"):
            if index:
                continue
            raise ValueError("Missing candidate count")
        count = int(row["count"])
        published = timestamp(row["published"])
        observed = timestamp(row["observed"])
        age = observed - published
        if count < 0 or age <= timedelta(0):
            raise ValueError("Counts must be nonnegative and observations must follow publication")
        if index == 0:
            value, cutoff, target_age = count, published, age
            continue
        # Keep history that was available before the candidate went out.
        distance = abs(age - target_age)
        if observed > cutoff or distance > target_age / 5:
            continue
        previous = matched.get(row["url"])
        if previous is None or distance < previous[0]:
            matched[row["url"]] = (distance, count)
    n = len(matched)
    if n < 5:
        return f"Insufficient history ({n} comparable posts). Report raw counts only."
    baseline = median(item[1] for item in matched.values())
    if not baseline:
        return f"Zero median ({n} comparable posts). Report raw counts only."
    return (f"{value} {target['metric']} vs median {baseline:g} across {n} comparable "
            f"posts at similar ages ({value / baseline:.2f}x).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", type=Path)
    args = parser.parse_args()
    try:
        with args.sheet.open(encoding="utf-8-sig", newline="") as stream:
            print(compare(list(csv.DictReader(stream))))
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))
