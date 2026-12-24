# SPDX-FileCopyrightText: 2026 Seiya Fukushima
# SPDX-License-Identifier: MIT

"""Sector-time bookkeeping for the theoretical-best delta."""


class DeltaCalculator:
    """Compute the delta against the sum of the best sector times."""

    def __init__(self, num_sectors=3):
        """Create a calculator for a track with `num_sectors` sectors."""
        if num_sectors < 1:
            raise ValueError('num_sectors must be >= 1')
        self.num_sectors = num_sectors
        self.reset()

    def reset(self):
        """Forget all recorded sector bests."""
        self.best = [None] * self.num_sectors
        self._last_sector = None
        self._last_time = None
        self._clear_lap(valid=False)

    def _clear_lap(self, valid):
        self._elapsed = 0.0
        self._ref = 0.0
        self._comparable = True
        self._valid = valid

    @property
    def theoretical_best(self):
        """Return the sum of the sector bests, or None if incomplete."""
        if any(b is None for b in self.best):
            return None
        return sum(self.best)

    def on_sector(self, sector, t):
        """
        Register that `sector` was completed at time `t` [s].

        Return the delta [s] against the sector bests, or None.
        """
        n = self.num_sectors
        if not 1 <= sector <= n:
            raise ValueError(f'sector must be in 1..{n}: {sector}')

        if (self._last_sector is None
                or sector != self._last_sector % n + 1
                or t <= self._last_time):
            # first event, skipped sector, or time going backwards: restart
            self._last_sector, self._last_time = sector, t
            self._clear_lap(valid=(sector == n))
            return None

        sector_time = t - self._last_time
        delta = None
        if self._valid:
            i = sector - 1
            self._elapsed += sector_time
            if self.best[i] is None:
                self._comparable = False
            if self._comparable:
                self._ref += self.best[i]
                delta = self._elapsed - self._ref
            if self.best[i] is None or sector_time < self.best[i]:
                self.best[i] = sector_time

        self._last_sector, self._last_time = sector, t
        if sector == n:
            self._clear_lap(valid=True)
        return delta
