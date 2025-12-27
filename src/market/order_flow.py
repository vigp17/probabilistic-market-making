import numpy as np

class PoissonOrderFlow:
    def __init__(self, lambda_buy: float, lambda_sell: float, dt: float):
        self.lambda_buy = lambda_buy
        self.lambda_sell = lambda_sell
        self.dt = dt

    def step(self):
        buy_arrival = np.random.rand() < self.lambda_buy * self.dt
        sell_arrival = np.random.rand() < self.lambda_sell * self.dt
        return buy_arrival, sell_arrival
