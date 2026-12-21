#!/usr/bin/env python3
"""Convert SubT-MRS ground_truth_path.csv (ns timestamps) to TUM trajectory format."""

import csv
import sys
from pathlib import Path


def main() -> None:
    repo_root = Path(__file__).resolve().parent.parent
    src = repo_root / "data" / "SubT_MRS_Hawkins_Long_Corridor_RC" / "ground_truth_path.csv"
    dst = repo_root / "results" / "gt_long_corridor.tum"
    dst.parent.mkdir(parents=True, exist_ok=True)

    if not src.exists():
        sys.exit(f"Ground truth CSV not found: {src}")

    count = 0
    with src.open("r", newline="") as fin, dst.open("w") as fout:
        reader = csv.DictReader(fin)
        for row in reader:
            ns = int(row["timestamp"])
            sec, rem = divmod(ns, 1_000_000_000)
            x = float(row["p_w_b_x"])
            y = float(row["p_w_b_y"])
            z = float(row["p_w_b_z"])
            qx = float(row["q_w_b_x"])
            qy = float(row["q_w_b_y"])
            qz = float(row["q_w_b_z"])
            qw = float(row["q_w_b_w"])
            fout.write(
                f"{sec}.{rem:09d} {x:.9f} {y:.9f} {z:.9f} "
                f"{qx:.9f} {qy:.9f} {qz:.9f} {qw:.9f}\n"
            )
            count += 1

    print(f"Wrote {count} exact-timestamp poses to {dst}")


if __name__ == "__main__":
    main()
