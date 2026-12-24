# SPDX-FileCopyrightText: 2026 Seiya Fukushima
# SPDX-License-Identifier: MIT

import pytest
from sector_delta.delta_calculator import DeltaCalculator


def feed(calc, events):
    return [calc.on_sector(s, t) for s, t in events]


def test_no_delta_on_first_lap():
    calc = DeltaCalculator(3)
    assert feed(calc, [(3, 0), (1, 30), (2, 62), (3, 90)]) == [None] * 4


def test_delta_on_second_lap():
    calc = DeltaCalculator(3)
    feed(calc, [(3, 0), (1, 30), (2, 62), (3, 90)])
    deltas = feed(calc, [(1, 120), (2, 150), (3, 182)])
    assert deltas == pytest.approx([0.0, -2.0, 2.0])


def test_theoretical_best():
    calc = DeltaCalculator(3)
    assert calc.theoretical_best is None
    feed(calc, [(3, 0), (1, 30), (2, 62), (3, 90),
                (1, 120), (2, 150), (3, 182)])
    assert calc.theoretical_best == pytest.approx(88.0)


def test_skipped_sector_restarts_lap():
    calc = DeltaCalculator(3)
    assert feed(calc, [(3, 0), (1, 30), (3, 60)]) == [None] * 3
    assert calc.on_sector(1, 90) == pytest.approx(0.0)


def test_invalid_sector_raises():
    with pytest.raises(ValueError):
        DeltaCalculator(3).on_sector(4, 0.0)


def test_reset_clears_bests():
    calc = DeltaCalculator(3)
    feed(calc, [(3, 0), (1, 30), (2, 62), (3, 90)])
    calc.reset()
    assert calc.theoretical_best is None
