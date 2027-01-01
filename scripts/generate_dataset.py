#!/usr/bin/env python3
"""Regenerate the benchmark's synthetic scenario and label files."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from procuregatebench.generator import write_dataset

count = write_dataset(ROOT / "data", seed=20261113)
print(f"Generated {count} synthetic cases and labels.")
