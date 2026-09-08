# TCV TradingView Indicators

Pine Script v6 research scripts. Current source version: **0.0.2**.

| Script | Purpose |
| --- | --- |
| [Regime Engine](TCV_Regime_Engine_v0.0.2.pine) | Confirmed direction, EMA cloud, optional informational ADX/ATR rank, regime alerts |
| [Execution Engine](TCV_Execution_Engine_v0.0.2.pine) | Strategy Tester simulation of EMA tag/reclaim entries with fixed ATR brackets |

## Installation

Open a script in TradingView's Pine Editor, paste the complete source, save it,
and add it to a chart. Compile and complete the [validation checklist](docs/hardening-validation.md)
before relying on results. Local checks are not a Pine compiler or broker emulator.
The Execution Engine requires standard charts; synthetic-price charts are rejected.

## Signal contract

- Presets resolve EMA lengths, five-bar persistence, and price/EMA trigger mode.
- Fast EMA must be shorter than Slow EMA. Manual lengths are bounded to 1–500
  (slow: 2–500).
- Regime stays neutral until there are five raw observations after the slow-length
  warm-up. This is a minimum history policy, not proof that EMA initialization effects vanish.
- A confirmed regime must match the latest closed bar and have at least the
  selected number of matching observations in the last five bars. This is **not
  majority voting or consecutive-bar counting**. At persistence 1, the current
  direction wins; an opposite latest bar cannot inherit an UP state from old votes.
- Equality produces neutral. State changes and regime alerts occur only at close.
- EMA lines and informational HUD metrics can move intrabar. The indicator's
  ADX/ATR toggles are informational; they do not change its direction state.
- ATR percentile uses `ta.percentrank()` and requires a full ATR lookback. It is
  distinct from ATR as a percentage of price. Old min/max thresholds and backtests
  are not directly comparable.
- The strategy's pullback is a same-bar EMA tag and reclaim; it may occur on a
  regime-flip bar and does not prove intrabar event ordering.

## Execution and risk contract

- **On close:** submit at the confirmed setup close.
- **Next bar close:** arm at the setup close, then attempt entry once at the next
  close. Recheck direction, filters, data readiness, and submission limits. A
  failed check expires the arm. A second EMA touch is not required. This mode does
  not mean next-bar open.
- Keep the declared calculation/order timing settings in Strategy Properties:
  orders on close, no recalculation on every tick or order fill. Overrides require
  a separate validation pass. Live orders sent after a session close may fill later.
- Submit `strategy.exit(loss=..., profit=...)` with each entry. Distances are ticks
  relative to the emulator's actual fill. Stop distance is ATR at submission times
  its multiplier, rounded up to at least one tick. Target is that rounded distance
  times R, rounded to the nearest tick with a one-tick minimum. Tick rounding can
  make the effective reward/risk ratio differ slightly from the input.
- The attached bracket persists; later ATR changes do not move it. Gaps and
  intrabar assumptions can still produce a fill beyond the stop price.
- Time stop counts bars elapsed since the actual fill bar, excluding that bar.
- Default size is **$1,000 notional**, not a fixed dollar-risk or equity-risk size.
- Default costs are **0.1% commission per fill and 1 tick slippage**. These are
  explicit illustrative assumptions; configure fees/slippage for the instrument
  in Strategy Properties. They are not broker-specific estimates.
- The HUD's Trades count uses emulator fills (closed plus open trades). It can
  lag a close fill until the next calculation. Entry/exit labels use recorded fill
  bars/prices and include round trips between calculations; only the latest 500
  labels are retained.
- Per-regime limits reserve **submissions**, including rejected orders, to avoid
  unlimited retries. Re-submits counts additional submissions within regimes,
  not filled re-entries. A regime change resets the reservation count.
- PB scoring requires an enabled positive weight. Negative weights are forbidden.
  Enabling its gate without enabling scoring raises an error. Missing data in an
  enabled positive-weight factor yields N/A and blocks a gated entry; disable the
  volume factor explicitly on symbols without usable volume. Zero-weight factors
  do not affect readiness or scores. Other entries still require positive ATR/price.

## Alerts

The Regime Engine exposes UP, DOWN and NEUTRAL transition alert conditions.
Create alerts with **Once Per Bar Close**. Recreate saved alerts after changing
script code or inputs because TradingView alerts use a saved snapshot.
The strategy supports TradingView's order-fill alerts; no webhook integration or
live order routing is included.

## Verification

Run from this repository:

```sh
rtk proxy python3 -B -m unittest discover -s tests -v
```

The focused harness exercises source-extracted pure rules and arming control flow,
including all 243 five-bar direction windows at thresholds 1–5. It does not emulate
Pine's series engine, `ta.*`, rollback, order fills, or compilation.

See [implementation status](docs/project-state/implementation-status.md) for current
evidence and outstanding TradingView checks. Version 0.0.2 replaces the untracked
0.0.1 filenames; historical results must be regenerated.
