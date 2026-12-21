"""
Deterministic (seed-driven) production-state timeline for the 28-day run.

Production is active 06:00-22:00 with a 10-minute changeover at each shift
boundary (06:00 startup, 14:00 shift handover, 22:00 shutdown), idle
overnight, and occasional ambient emergency-stop (e_stop) windows randomly
carved out of active time (rare background events -- the CONTROLLED, named
S1-S6 safety-override instances are injected separately and later, in Step 5,
on top of this ambient schedule).

This is precomputed once (not a SimPy process) because it is a pure function
of time -- every agent process just queries state_at(t); nothing about it
depends on agent behaviour, so there is no reason to pay discrete-event
overhead for it.
"""

import bisect

import numpy as np

DAY_SECONDS = 86400
SHIFT_A_START = 6 * 3600
SHIFT_A_END = 14 * 3600
SHIFT_B_END = 22 * 3600
CHANGEOVER_SECONDS = 10 * 60
AMBIENT_ESTOP_PER_DAY_MEAN = 0.3  # rare background e_stops; S1-S6 add their own later
AMBIENT_ESTOP_DURATION_RANGE = (120, 600)  # seconds


class ProductionSchedule:
    def __init__(self, num_days: int, seed: int):
        self.num_days = num_days
        self.total_seconds = num_days * DAY_SECONDS
        self._intervals = self._build(seed)
        self._starts = [iv[0] for iv in self._intervals]

    def _build(self, seed: int) -> list:
        intervals = []
        for day in range(self.num_days):
            d0 = day * DAY_SECONDS
            idle1_end = d0 + SHIFT_A_START
            co1_end = idle1_end + CHANGEOVER_SECONDS
            shiftA_end = d0 + SHIFT_A_END
            co2_end = shiftA_end + CHANGEOVER_SECONDS
            shiftB_end = d0 + SHIFT_B_END
            co3_end = shiftB_end + CHANGEOVER_SECONDS
            idle2_end = d0 + DAY_SECONDS
            intervals += [
                (d0, idle1_end, "idle"),
                (idle1_end, co1_end, "changeover"),
                (co1_end, shiftA_end, "active"),
                (shiftA_end, co2_end, "changeover"),
                (co2_end, shiftB_end, "active"),
                (shiftB_end, co3_end, "changeover"),
                (co3_end, idle2_end, "idle"),
            ]

        rng = np.random.default_rng(seed)
        n_estops_per_day = rng.poisson(AMBIENT_ESTOP_PER_DAY_MEAN, size=self.num_days)
        for day, n_events in enumerate(n_estops_per_day):
            for _ in range(int(n_events)):
                active_spans = [
                    iv for iv in intervals
                    if iv[2] == "active" and day * DAY_SECONDS <= iv[0] < (day + 1) * DAY_SECONDS
                ]
                span = active_spans[rng.integers(0, len(active_spans))]
                duration = rng.uniform(*AMBIENT_ESTOP_DURATION_RANGE)
                usable = (span[1] - span[0]) - duration
                if usable <= 0:
                    continue
                estop_start = span[0] + rng.uniform(0, usable)
                estop_end = estop_start + duration
                intervals.remove(span)
                intervals += [
                    (span[0], estop_start, "active"),
                    (estop_start, estop_end, "e_stop"),
                    (estop_end, span[1], "active"),
                ]

        intervals.sort(key=lambda iv: iv[0])
        return intervals

    def state_at(self, t: float) -> str:
        idx = bisect.bisect_right(self._starts, t) - 1
        idx = max(0, min(idx, len(self._intervals) - 1))
        return self._intervals[idx][2]

    def shift_id_at(self, t: float) -> str:
        tod = t % DAY_SECONDS
        if SHIFT_A_START <= tod < SHIFT_A_END:
            return "shift_A"
        if SHIFT_A_END <= tod < SHIFT_B_END:
            return "shift_B"
        return "off_hours"

    def day_index_at(self, t: float) -> int:
        return int(t // DAY_SECONDS)

    def next_active_start_after(self, t: float) -> float:
        """First moment >= t where state is 'active' (for agents waiting out idle/changeover/e_stop)."""
        idx = bisect.bisect_right(self._starts, t) - 1
        idx = max(0, idx)
        while idx < len(self._intervals):
            start, end, state = self._intervals[idx]
            if state == "active" and t < end:
                return max(t, start)
            idx += 1
        return self.total_seconds

    def is_weekend(self, t: float) -> bool:
        # Day 0 (index 0) is defined as a Monday for this synthetic calendar.
        return (self.day_index_at(t) % 7) in (5, 6)

    def is_monday_catchup(self, t: float) -> bool:
        day = self.day_index_at(t)
        return day % 7 == 0 and day > 0

    def intervals_of_state(self, state: str, min_start: float = 0.0) -> list:
        return [iv for iv in self._intervals if iv[2] == state and iv[0] >= min_start]

    def active_interval_end(self, t: float) -> float:
        idx = bisect.bisect_right(self._starts, t) - 1
        idx = max(0, min(idx, len(self._intervals) - 1))
        return self._intervals[idx][1]
