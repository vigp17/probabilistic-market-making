# Probabilistic Market-Making Simulator

An event-driven market-making simulator that models stochastic prices, random order flow, and spread-dependent execution.  
The strategy dynamically selects bid–ask spreads by maximizing **expected value (EV)** while controlling inventory risk.

---

## Motivation

Market making is not about predicting prices — it is about deciding **where to quote** under uncertainty.

This project studies how a market maker can:
- capture bid–ask spread,
- manage execution probability,
- and control inventory risk,

using **explicit expected-value optimization** rather than black-box prediction models.

---

## What This Project Does

- Simulates a stochastic market with random price movements
- Models buy/sell order arrivals using Poisson processes
- Applies spread-dependent execution probability
- Tracks cash, inventory, and mark-to-market PnL
- Dynamically chooses spreads that maximize expected value
- Skews quotes to control inventory risk

---

## Strategy Overview

At each time step, the market maker:
1. Observes the current mid-price and inventory
2. Evaluates a set of candidate bid–ask spreads
3. Computes expected value for each spread:
   - expected spread capture
   - minus inventory risk penalty
4. Selects the spread with the highest EV
5. Skews quotes to reduce inventory imbalance

This mirrors how real market-making desks reason about quoting decisions.

---

## Project Structure

```text
probabilistic-market-making/
├── src/
│   ├── market/
│   │   ├── price_process.py
│   │   ├── order_flow.py
│   │   ├── order_book.py
│   │   └── market_simulator.py
│   ├── strategy/
│   │   └── ev_market_maker.py
│   ├── backtest/
│   │   └── metrics.py
│   └── run_simulation.py
├── config/
├── results/
├── requirements.txt
└── README.md

```
## Notes on Project Structure
### Some directories (e.g., config/, backtest/, results/) are intentionally included to reflect a scalable  research workflow and to support future extensions such as parameter sweeps, performance analysis, and automated testing.


## Model Assumptions
1. Price dynamics: discrete-time random walk
2. Order arrivals: Poisson buy/sell processes
3. Execution probability: exponentially decays with distance from mid-price
4. Risk control: inventory-aware quote skewing and quadratic inventory penalty

# How to run
1. python3 -m venv venv
2. source venv/bin/activate
3. pip install -r requirements.txt
4. PYTHONPATH=src python src/run_simulation.py