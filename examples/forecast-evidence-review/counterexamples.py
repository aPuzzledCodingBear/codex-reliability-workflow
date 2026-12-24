"""Synthetic examples. No network or external data."""
from fractions import Fraction as F


def require(ok):
    if not ok:
        raise ValueError("counterexample failed")


# Output rises from 100 to 108. Usage per customer can reverse headcount.
require(108 / F(6, 5) < 100 < 108 / F(1))
# Same 30 upgrades, different free units and displacement of legacy sales.
net = [30 - free - displaced for free, displaced in [(0, 8), (24, 8)]]
require(min(net) < 0 < max(net))
# Site count alone omits operating days.
require(6 * 20 < 5 * 30 < 6 * 30)
# A signal already triggered before the event cannot locate its onset.
require(all(x > 10 for x in (12, 11)))
# Cash after purchases changes sign with collection timing.
require(70 + 2 - 80 < 0 < 70 + 22 - 80)
# Conditional accuracy rewards silence. Scheduled hits preserve coverage.
require(F(1, 1) > F(4, 5) and F(1, 5) < F(4, 5))
print("Six synthetic checks passed.")
