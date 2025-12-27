from market.price_process import RandomWalkPrice
from market.order_flow import PoissonOrderFlow
from market.order_book import SpreadDependentOrderBook
from strategy.ev_market_maker import InventorySkewMarketMaker
from market.market_simulator import MarketSimulator
from strategy.ev_market_maker import EVOptimizedMarketMaker


import matplotlib.pyplot as plt

def main():
    price = RandomWalkPrice(s0=100.0, sigma=1.0, dt=0.01)
    flow = PoissonOrderFlow(lambda_buy=5, lambda_sell=5, dt=0.01)
    book = SpreadDependentOrderBook(k=8.0, seed=42)

    p_buy = flow.lambda_buy * flow.dt
    p_sell = flow.lambda_sell * flow.dt
    strategy = EVOptimizedMarketMaker(
        spread_candidates=[0.1, 0.2, 0.3, 0.5, 0.8, 1.2],
        k=book.k,                 # from SpreadDependentOrderBook
        p_buy_arrival=p_buy,
        p_sell_arrival=p_sell,
        skew=0.02,
        inv_widen=0.01,
        gamma=0.05,               # risk aversion (increase to control inventory more)
        alpha=0.0,                # adverse selection (set >0 later)
        max_spread=3.0
)

    sim = MarketSimulator(price, flow, book, strategy)
    pnl = sim.run(n_steps=10_000)

    plt.plot(pnl)
    plt.title("PnL over time")
    plt.xlabel("Time")
    plt.ylabel("PnL")
    plt.show()

    print(f"Trades executed: {sim.trades}")
    print(f"Final PnL: {pnl[-1]:.2f}")

    print(f"Final inventory: {sim.inventory}")
    print(f"Max |inventory|: {max(abs(x) for x in sim.inv_history)}")
    print(f"Last chosen spread: {strategy.last_chosen_spread}")


    
if __name__ == "__main__":
    main()


