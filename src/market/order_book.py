import numpy as np

class SpreadDependentOrderBook:
    """
    Fill probability decays with distance from mid:
        p_fill(delta) = exp(-k * delta)
    where delta >= 0 is how far your quote is from the mid.
    """

    def __init__(self, k: float, max_prob: float = 1.0, min_prob: float = 0.0, seed: int | None = None):
        if k <= 0:
            raise ValueError("k must be > 0")
        self.k = k
        self.max_prob = max_prob
        self.min_prob = min_prob
        self.rng = np.random.default_rng(seed)

    def fill_probability(self, delta: float) -> float:
        delta = max(0.0, float(delta))
        p = float(np.exp(-self.k * delta))
        # clamp to [min_prob, max_prob]
        p = max(self.min_prob, min(self.max_prob, p))
        return p

    def try_fill(self, order_arrives: bool, delta: float) -> bool:
        if not order_arrives:
            return False
        p = self.fill_probability(delta)
        return self.rng.random() < p
