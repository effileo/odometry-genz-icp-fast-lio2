#!/usr/bin/env python3
"""Render report/report.html to report/Odometry_Assignment_Combination7_UGR_7071_16.pdf via Chrome headless."""

import argparse
import subprocess
import sys
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--html",
        default=str(Path(__file__).resolve().parent.parent / "report" / "report.html"),
    )
    parser.add_argument(
        "--pdf",
        default=str(
            Path(__file__).resolve().parent.parent
            / "report"
            / "Odometry_Assignment_Combination7_UGR_7071_16.pdf"
        ),
    )
    args = parser.parse_args()

    html_path = Path(args.html).resolve()
    pdf_path = Path(args.pdf).resolve()
    if not html_path.exists():
        sys.exit(f"HTML report not found: {html_path}")

    cmd = [
        "google-chrome",
        "--headless",
        "--disable-gpu",
        "--no-sandbox",
        f"--print-to-pdf={pdf_path}",
        "--no-pdf-header-footer",
        html_path.as_uri(),
    ]
    subprocess.run(cmd, check=True)
    print(f"Rendered PDF: {pdf_path}")

    # Report page count if pdfinfo is available
    res = subprocess.run(["pdfinfo", str(pdf_path)], capture_output=True, text=True)
    if res.returncode == 0:
        for line in res.stdout.splitlines():
            if line.startswith("Pages:"):
                print(line)


if __name__ == "__main__":
    main()

