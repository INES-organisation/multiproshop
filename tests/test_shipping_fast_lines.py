"""Lignes rapides et délai annoncé par produit (boutiques partenaires, 17/12/2026)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from services.shipping_service import announced_days, fast_methods  # noqa: E402

M = [  # relevé réel CJ vers la France pour la lampe vedette de Sérénis
    {'code': 'Sensitive', 'price': 12.29, 'delivery_time': '7-12'},
    {'code': 'Euro F', 'price': 12.38, 'delivery_time': '12-20'},
    {'code': 'Liquid', 'price': 12.76, 'delivery_time': '7-11'},
    {'code': 'Fast', 'price': 15.10, 'delivery_time': '6-9'},
    {'code': 'Postal', 'price': 13.56, 'delivery_time': '12-50'},
]


def test_slow_lines_dropped_when_a_fast_one_exists():
    assert [m['code'] for m in fast_methods(M)] == ['Sensitive', 'Liquid', 'Fast']


def test_only_slow_lines_are_kept_rather_than_nothing():
    slow = [m for m in M if m['code'] in ('Euro F', 'Postal')]
    assert fast_methods(slow) == slow


def test_announced_days_cheapest_fast_line_plus_preparation():
    assert announced_days(M) == '8-15'          # Sensitive 7-12 + 1 à 3 j de préparation
    assert announced_days([{'price': 5, 'delivery_time': '4-10'}]) == '5-13'
    assert announced_days([]) is None
