"""Download the RetailRocket e-commerce dataset into data/raw/.

The dataset is the public RetailRocket implicit-feedback e-commerce dataset
(visitor view / addtocart / transaction events over ~4.5 months). It is
mirrored on the Hugging Face Hub so it can be fetched without Kaggle auth.
"""
from __future__ import annotations

import sys
import urllib.request
from pathlib import Path

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"
BASE = (
    "https://huggingface.co/datasets/DanielKiani/RetailRocket-Recommender-Data/"
    "resolve/main/data/RetailRocket-Recommender-Data/data"
)

# item_properties_* are only needed for the category-level analysis. They are
# large (~850 MB combined); pass --with-properties to fetch them.
CORE_FILES = ["events.csv", "category_tree.csv"]
PROPERTY_FILES = ["item_properties_part1.csv", "item_properties_part2.csv"]


def download(name: str) -> None:
    dest = RAW_DIR / name
    if dest.exists() and dest.stat().st_size > 0:
        print(f"[skip] {name} already present ({dest.stat().st_size/1e6:.1f} MB)")
        return
    url = f"{BASE}/{name}"
    print(f"[get ] {name} <- {url}")
    urllib.request.urlretrieve(url, dest)
    print(f"[done] {name} ({dest.stat().st_size/1e6:.1f} MB)")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    files = list(CORE_FILES)
    if "--with-properties" in sys.argv:
        files += PROPERTY_FILES
    for name in files:
        download(name)
    print("\nDone. Raw files in", RAW_DIR)


if __name__ == "__main__":
    main()
