"""Sharpest-sprint paper bot: earlier proof, faster turnover, hard exits.

Paper money on make.fun's pumpfun-replay harness over a fresh 6-hour
window. The guardrails demand at least 20 round trips and a finish
above cash, so this bot trades smaller and sooner than a moonshot
hunter: it buys coins that already show a crowd, then leaves on the
first sign the crowd has gone.

Entry, all required:
  * 30+ trades and 2.5+ SOL of real quote reserves, so the exit is
    backed by money that actually arrived, not virtual curve depth;
  * price 1.35x to 4.5x the first price observed: demand is proven,
    the vertical part of the move is not being chased;
  * 0.12 SOL at full conviction (2.5x+ run-up), two thirds of that
    for a marginal signal, one buy per mint ever, strongest first.

Exit, first trigger wins, whole position:
  * +50% over average cost banks the move;
  * -15% admits the thesis failed before it can compound;
  * after peaking at +25% or more, an 18% fall from the peak locks
    in most of what was won;
  * 1,200 slots held without reaching +5% means the coin went quiet;
  * 3,500 slots held at all frees the slot for a fresher candidate.

Price is virtual quote over virtual token reserves. Every decision is
a deterministic function of the batches seen: no clock, no randomness,
mints always walked in sorted order.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "vendor"))

import makefun_bot  # noqa: E402

SOL = makefun_bot.LAMPORTS_PER_SOL
FULL_STAKE = 12 * SOL // 100
MIN_TRADES = 30
MIN_REAL_QUOTE = 5 * SOL // 2
MIN_RUNUP = 1.35
MAX_RUNUP = 4.5
TAKE_PROFIT = 1.50
STOP_LOSS = 0.85
TRAIL_ARM = 1.25
TRAIL_KEEP = 0.82
STALL_SLOTS = 1200
STALL_RATIO = 1.05
MAX_HOLD_SLOTS = 3500
SLIPPAGE_BPS = 2000

first_price = {}
bought = set()
held_since = {}
peak_price = {}


def price_of(curve):
    if curve.virtual_token_reserves <= 0:
        return None
    return curve.virtual_quote_reserves / curve.virtual_token_reserves


def on_batch(state, batch):
    caps = state.hello["caps"]
    tx = state.tx_fee_lamports()
    orders = []
    order_cap = caps["max_orders_per_batch"]

    for mint in sorted(state.curves):
        if mint not in first_price:
            seen = price_of(state.curves[mint])
            if seen:
                first_price[mint] = seen

    # Exits first: a freed slot and freed cash can work again this batch.
    for mint in sorted(state.positions):
        if len(orders) >= order_cap:
            break
        holding = state.positions[mint]
        curve = state.curves.get(mint)
        if curve is None or curve.complete or holding.token_amount <= 0:
            continue
        price = price_of(curve)
        if not price:
            continue
        if mint not in held_since:
            held_since[mint] = state.slot
            peak_price[mint] = price
        peak_price[mint] = max(peak_price.get(mint, price), price)
        cost = holding.cost_lamports / holding.token_amount
        ratio = price / cost if cost > 0 else 1.0
        peak_ratio = peak_price[mint] / cost if cost > 0 else 1.0
        held = state.slot - held_since[mint]
        leaving = (
            ratio >= TAKE_PROFIT
            or ratio <= STOP_LOSS
            or (peak_ratio >= TRAIL_ARM
                and price <= TRAIL_KEEP * peak_price[mint])
            or (held >= STALL_SLOTS and ratio < STALL_RATIO)
            or held >= MAX_HOLD_SLOTS
        )
        if leaving:
            orders.append({
                "side": "sell",
                "mint": mint,
                "token_amount": holding.token_amount,
                "max_slippage_bps": SLIPPAGE_BPS,
            })
            held_since.pop(mint, None)
            peak_price.pop(mint, None)
    if len(orders) >= order_cap:
        return orders[:order_cap]

    slots = caps["max_open_positions"] - state.committed_position_count()
    free = state.free_cash_lamports()
    candidates = []
    for mint in sorted(state.curves):
        if mint in bought or mint in state.positions:
            continue
        curve = state.curves[mint]
        if curve.complete or curve.trades < MIN_TRADES:
            continue
        if curve.real_quote_reserves < MIN_REAL_QUOTE:
            continue
        price = price_of(curve)
        start = first_price.get(mint)
        if not price or not start:
            continue
        runup = price / start
        if MIN_RUNUP <= runup <= MAX_RUNUP:
            candidates.append((runup, mint))
    candidates.sort(reverse=True)

    for runup, mint in candidates:
        if slots <= 0 or len(orders) >= order_cap:
            break
        # Conviction sizing: a proven 2.5x crowd earns the full stake,
        # a marginal 1.35x signal starts at two thirds and must prove
        # itself before the bot would ever add (it never re-buys).
        stake = FULL_STAKE if runup >= 2.5 else 2 * FULL_STAKE // 3
        amount = min(stake, state.max_buy_lamports(mint))
        if amount < SOL // 100 or free < amount + tx:
            continue
        orders.append({
            "side": "buy",
            "mint": mint,
            "quote_lamports": amount,
            "max_slippage_bps": SLIPPAGE_BPS,
        })
        bought.add(mint)
        free -= amount + tx
        slots -= 1
    return orders


if __name__ == "__main__":
    makefun_bot.run(on_batch)
