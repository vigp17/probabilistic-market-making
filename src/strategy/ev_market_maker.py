import math
from typing import Iterable

class EVOptimizedMarketMaker:
    """
    Chooses base_spread each step by maximizing:
        EV = pA * (delta_a - alpha) + pB * (delta_b - alpha) - gamma * E[(q + Δq)^2]

    - Fill probabilities use:
        pA = p_buy_arrival * exp(-k * delta_a)
        pB = p_sell_arrival * exp(-k * delta_b)

    - Inventory skew:
        bid = mid - (half + skew*q)
        ask = mid + (half - skew*q)
      with optional widening:
        half = 0.5*base_spread + inv_widen*|q|
    """

    def __init__(
        self,
        spread_candidates: Iterable[float],
        k: float,
        p_buy_arrival: float,
        p_sell_arrival: float,
        skew: float = 0.02,
        inv_widen: float = 0.01,
        gamma: float = 0.05,
        alpha: float = 0.0,
        min_spread: float = 1e-6,
        max_spread: float | None = None,
    ):
        self.spread_candidates = [float(s) for s in spread_candidates]
        if not self.spread_candidates:
            raise ValueError("spread_candidates must be non-empty")

        if k <= 0:
            raise ValueError("k must be > 0")
        self.k = float(k)

        # arrival probabilities per step (lambda * dt)
        self.p_buy_arrival = float(p_buy_arrival)
        self.p_sell_arrival = float(p_sell_arrival)
        if not (0.0 <= self.p_buy_arrival <= 1.0 and 0.0 <= self.p_sell_arrival <= 1.0):
            raise ValueError("p_buy_arrival and p_sell_arrival must be in [0, 1]")

        if skew < 0 or inv_widen < 0 or gamma < 0 or alpha < 0:
            raise ValueError("skew, inv_widen, gamma, alpha must be >= 0")

        self.skew = float(skew)
        self.inv_widen = float(inv_widen)
        self.gamma = float(gamma)
        self.alpha = float(alpha)

        self.min_spread = float(min_spread)
        self.max_spread = None if max_spread is None else float(max_spread)

        self.last_chosen_spread = None

    def _fill_prob(self, delta: float) -> float:
        # p_fill(delta) = exp(-k*delta), clipped to [0,1]
        delta = max(0.0, float(delta))
        p = math.exp(-self.k * delta)
        if p < 0.0: p = 0.0
        if p > 1.0: p = 1.0
        return p

    def _quotes_for_spread(self, mid: float, q: int, base_spread: float):
        # widen with |q|
        half = 0.5 * base_spread + self.inv_widen * abs(q)

        bid = mid - (half + self.skew * q)
        ask = mid + (half - self.skew * q)

        # enforce minimum spread
        spread = ask - bid
        if spread < self.min_spread:
            m = 0.5 * (ask + bid)
            bid = m - 0.5 * self.min_spread
            ask = m + 0.5 * self.min_spread
            spread = self.min_spread

        # optionally cap spread
        if self.max_spread is not None and spread > self.max_spread:
            m = 0.5 * (ask + bid)
            bid = m - 0.5 * self.max_spread
            ask = m + 0.5 * self.max_spread

        return bid, ask

    def quote(self, mid_price: float, inventory: int):
        mid = float(mid_price)
        q = int(inventory)

        best = None  # (objective, bid, ask, chosen_spread)

        for s in self.spread_candidates:
            bid, ask = self._quotes_for_spread(mid, q, s)

            delta_b = max(0.0, mid - bid)
            delta_a = max(0.0, ask - mid)

            # execution probabilities per step
            pA = self.p_buy_arrival * self._fill_prob(delta_a)   # ask fill prob
            pB = self.p_sell_arrival * self._fill_prob(delta_b)  # bid fill prob

            # expected spread-capture profit (simple EV model)
            ev_profit = pA * max(0.0, delta_a - self.alpha) + pB * max(0.0, delta_b - self.alpha)

            # Δq outcomes: ask fill -> -1, bid fill -> +1, both -> 0
            # assuming independent fills:
            # E[(q+Δq)^2] = q^2 + 2qE[Δq] + E[Δq^2]
            E_dq = (pB - pA)
            E_dq2 = (pA + pB - 2.0 * pA * pB)

            E_q2_next = (q * q) + 2.0 * q * E_dq + E_dq2

            objective = ev_profit - self.gamma * E_q2_next

            if (best is None) or (objective > best[0]):
                best = (objective, bid, ask, s)

        _, bid, ask, chosen = best
        self.last_chosen_spread = chosen
        return bid, ask


class InventorySkewMarketMaker:
    """
    Inventory-aware quoting around mid.

    Quotes:
        bid = mid - (base_spread/2 + skew*inventory)
        ask = mid + (base_spread/2 - skew*inventory)

    Intuition:
      - If inventory > 0 (too long), we want to SELL:
          ask moves closer to mid (more likely to fill)
          bid moves further from mid (less likely to buy more)
      - If inventory < 0 (too short), we want to BUY:
          bid moves closer to mid
          ask moves further from mid

    We also optionally widen spreads with |inventory| (risk control):
        half_spread += inv_widen * abs(inventory)
    """

    def __init__(
        self,
        base_spread: float,
        skew: float,
        inv_widen: float = 0.0,
        min_spread: float = 1e-6,
        max_spread: float | None = None,
    ):
        if base_spread <= 0:
            raise ValueError("base_spread must be > 0")
        if skew < 0:
            raise ValueError("skew must be >= 0")
        if inv_widen < 0:
            raise ValueError("inv_widen must be >= 0")
        self.base_spread = float(base_spread)
        self.skew = float(skew)
        self.inv_widen = float(inv_widen)
        self.min_spread = float(min_spread)
        self.max_spread = None if max_spread is None else float(max_spread)

    def quote(self, mid_price: float, inventory: int):
        inv = int(inventory)

        # base half-spread, optionally widened with inventory magnitude
        half = 0.5 * self.base_spread + self.inv_widen * abs(inv)

        # inventory skew: push bid/ask asymmetrically
        # (positive inv -> lower bid, lower ask)
        bid = mid_price - (half + self.skew * inv)
        ask = mid_price + (half - self.skew * inv)

        # enforce a minimum spread (ask must be above bid)
        spread = ask - bid
        if spread < self.min_spread:
            mid = 0.5 * (ask + bid)
            bid = mid - 0.5 * self.min_spread
            ask = mid + 0.5 * self.min_spread
            spread = self.min_spread

        # optionally cap spread (keeps fills from going to ~0 forever)
        if self.max_spread is not None and spread > self.max_spread:
            mid = 0.5 * (ask + bid)
            bid = mid - 0.5 * self.max_spread
            ask = mid + 0.5 * self.max_spread

        return bid, ask

