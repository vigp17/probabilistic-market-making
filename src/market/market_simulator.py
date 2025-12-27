class MarketSimulator:
    def __init__(self, price_process, order_flow, order_book, strategy):
        self.price_process = price_process
        self.order_flow = order_flow
        self.order_book = order_book
        self.strategy = strategy

        self.cash = 0.0
        self.inventory = 0
        self.history = []
        self.inv_history = []
        self.trades = 0  # useful metric

    def step(self):
        mid = self.price_process.step()
        bid, ask = self.strategy.quote(mid, self.inventory)

        # distances from mid (>= 0)
        delta_b = max(0.0, mid - bid)
        delta_a = max(0.0, ask - mid)

        self.inv_history.append(self.inventory)

        buy_arrival, sell_arrival = self.order_flow.step()

        # If a BUY market order arrives, it may fill your ASK (you sell)
        ask_filled = self.order_book.try_fill(buy_arrival, delta_a)
        if ask_filled:
            self.cash += ask
            self.inventory -= 1
            self.trades += 1

        # If a SELL market order arrives, it may fill your BID (you buy)
        bid_filled = self.order_book.try_fill(sell_arrival, delta_b)
        if bid_filled:
            self.cash -= bid
            self.inventory += 1
            self.trades += 1

        value = self.cash + self.inventory * mid
        self.history.append(value)

    def run(self, n_steps: int):
        for _ in range(n_steps):
            self.step()
        return self.history
