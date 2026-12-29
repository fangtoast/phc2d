"""Rank adjacent-band discovery candidates under optional frequency constraints."""
from __future__ import annotations

from dataclasses import dataclass
from math import isfinite


@dataclass(frozen=True)
class GapRequest:
    """Band numbers are one-based. All frequency errors are absolute in a/lambda."""

    band: int
    mode: str = "free"
    frequency: float | None = None
    tolerance: float = 0.002

    def __post_init__(self):
        if not isinstance(self.band, int) or self.band < 1 or self.mode not in {"free", "cover", "center"}:
            raise ValueError("invalid lower band or frequency mode")
        if (self.mode == "free") != (self.frequency is None):
            raise ValueError("specify a frequency only for cover/center")
        if self.frequency is not None and not (0 < self.frequency < float("inf")):
            raise ValueError("expected a positive finite frequency")
        if not isfinite(self.tolerance) or self.tolerance <= 0:
            raise ValueError("invalid center tolerance")

    def accepts(self, low, high, error=0.0):
        """Require both a resolved gap and a conservative frequency match."""
        if not all(map(isfinite, (low, high, error))) or low < 0 or error < 0:
            return False
        if high - low <= 2 * error:
            return False
        if self.frequency is None:
            return True
        if not low + error < self.frequency < high - error:
            return False
        return self.mode != "center" or abs((high + low) / 2 - self.frequency) + error <= self.tolerance

    def merit(self, low, high, margin=0.0):
        """Soft ranking during search. Final decisions always use accepts()."""
        width = 2 * (high - low) / (high + low)
        if self.frequency is None:
            return width
        miss = max(0, low + margin - self.frequency, self.frequency + margin - high)
        if self.mode == "center":
            miss += max(0, abs((high + low) / 2 - self.frequency) + margin - self.tolerance)
        return width - 8 * miss

    def interval(self, low, high, error):
        if not self.accepts(low, high, error):
            raise ValueError("unresolved or infeasible")
        return tuple(2 * (high - low + sign * 2 * error) / (high + low) for sign in (-1, 1))



def select_restarts(edited, generated, count, request, *, reserve=3, margin=0.0008):
    """Retain distinct masks from both sources before filling by constrained merit.

    Pools contain (mask, measurement) pairs. Within each source, reserve slots for
    its highest-ranked entries. Repeated masks consume only one overall slot.
    """
    if reserve < 0 or count < 1 or 2 * reserve > count:
        raise ValueError("invalid restart count or per-source reservation")

    def score(entry):
        row = entry[1]
        return -request.merit(row["lower"], row["upper"], margin)

    first = sorted(edited, key=score)
    second = sorted(generated, key=score)
    selected = []
    used = set()
    for entry in first[:reserve] + second[:reserve] + sorted(first + second, key=score):
        digest = entry[1]["mask_sha"]
        if digest not in used:
            selected.append(entry)
            used.add(digest)
        if len(selected) == count:
            break
    return selected
