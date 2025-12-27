import numpy as np

class RandomWalkPrice:
    def __init__(self, s0: float, sigma: float, dt: float):
        self.s = s0
        self.sigma = sigma
        self.dt = dt

    def step(self) -> float:
        shock = self.sigma * np.sqrt(self.dt) * np.random.randn()
        self.s += shock
        return self.s
