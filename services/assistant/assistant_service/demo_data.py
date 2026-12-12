"""
FILE: services/assistant/assistant_service/demo_data.py
DOES: The fictional dataset the public demo answers from.
HOLDS: Six demo units with reported sales, system sales, deposits and a region, the royalty rate and the tolerance. The first three units are the ones the royalty
      sandbox on the website uses (same figures), so the two demos tell one story.
"""
from decimal import Decimal
from typing import Any

ROYALTY_PCT = Decimal("6")
TOLERANCE_PCT = Decimal("1")
UNITS: list[dict[str, Any]] = [
    {"unit": "Unit 042", "region": "South", "reported": 118400, "system": 124950, "deposits": 124950},
    {"unit": "Unit 017", "region": "South", "reported": 98000, "system": 98000, "deposits": 98000},
    {"unit": "Unit 088", "region": "West", "reported": 76000, "system": 81500, "deposits": 76100},
    {"unit": "Unit 120", "region": "East", "reported": 143000, "system": 151200, "deposits": 151200},
    {"unit": "Unit 009", "region": "East", "reported": 88000, "system": 88100, "deposits": 88100},
    {"unit": "Unit 061", "region": "West", "reported": 102000, "system": 109800, "deposits": 109800},
]
