# Hardening validation — 0.0.2

## Local evidence

The Python regression harness reads the actual Pine sources. It covers symmetric
regime decisions across all five-bar windows, current-direction confirmation,
next-close timing, expiration on gate/direction changes, unconfirmed-bar behavior,
open-position cancellation, and positive tick rounding. Structural checks require
both entry paths to submit brackets and diagnostic plots to avoid the price scale.

This evidence does not establish Pine compilation, TradingView numerical parity,
broker-emulator fills, or profitability.

## User-observed TradingView smoke checks — 2026-09-08

- Regime Engine: screenshot shows Coinbase BTCUSD 4H, Conservative, EMA 20/60,
  persistence 4 of 5, state UP, and the HUD/cloud rendered.
- Execution Engine v0.0.2: screenshot shows Coinbase BTCUSD 12H, Moderate, Long only,
  EMA 20/60, persistence 2 of 5, visible entry/exit markers and 197 entries in the HUD.
  PB scoring and regime gates are off. The displayed state is NEUTRAL.
- Evidence is supplied by the user in the current session. Full inputs, historical
  range, fill timing, Strategy Properties, compiler warnings, and Bar Magnifier
  settings are not established by those images. The tests below remain pending.

## TradingView acceptance — pending

Record symbol/exchange, timeframe, date range, script version, preset/manual inputs,
Strategy Properties, Bar Magnifier setting, and pass/fail evidence for each run.
Do not treat an unchecked item as passed.

- [ ] Compile both scripts under Pine v6 with no errors or calculation warnings.
- [ ] Compare both regime states on identical inputs across Degen, Aggressive,
  Moderate, Conservative and Manual. Include neutral/equality and early history.
- [ ] Replay mixed directional windows: Degen one UP then four DOWN ends DOWN;
  Moderate two UP then three DOWN ends DOWN. Mirror the sequences for UP.
- [ ] Reload after closed bars; confirmed states and setup bars remain consistent.
  Observe the live bar separately; EMA/HUD movement is expected.
- [ ] In Next bar close mode, setup bar N has no entry; eligible N+1 enters at its
  close. A changed direction or failed gate on N+1 cancels entry. No delayed N+2 entry.
- [ ] In On close mode, an eligible setup submits at N close. Confirm the emulator
  fill and fill labels with slippage enabled.
- [ ] For both directions, choose a trade whose first post-entry bar crosses its
  stop. Verify the bracket exits during that bar, not after its close.
- [ ] Verify bracket prices are based on actual fill plus/minus the fixed tick
  distances, and remain unchanged as ATR changes. Inspect a gap through the stop.
- [ ] Compare ambiguous stop-and-target bars with Bar Magnifier enabled/disabled;
  record differences as fill-model sensitivity, not a signal improvement.
- [ ] Test one-bar time stop, early stop/target exits, flat-to-flat round trips,
  rejected entries, and per-regime limits. Reconcile Trades with Strategy Tester;
  Re-submits and limits count submissions, not fills.
- [ ] Test minimum/maximum legal inputs and rejected fast>=slow, nonpositive risk,
  negative weights, all-zero scoring weights, and gate-without-scoring settings.
- [ ] Test no-volume/zero-volume symbols, flat prices, insufficient ATR history,
  and scoring with the unavailable factor disabled or weighted zero.
- [ ] Compare ATR rank with TradingView's `ta.percentrank()` on the same series and
  lookback. Include equal ATR values and an extreme outlier.
- [ ] Use intraday and daily standard charts. Confirm seconds charts pass the
  Degen fit check and multi-day/week/month labels retain their multiplier.
- [ ] Verify the strategy rejects Heikin Ashi/Renko and other nonstandard charts.
- [ ] Verify regime alerts fire only at confirmed transitions; recreate alerts
  after source changes. Check Data Window diagnostics do not flatten price scale.
- [ ] Rerun with realistic fees/slippage, separate development/holdout periods,
  and multiple symbols. Do not infer predictive quality from fixing code defects.

## Change decisions

Current-direction confirmation preserves the meaning of low persistence presets
while removing directional priority. Next-close timing follows the original input's
documented intent. Fixed brackets define R at submission and remove the unprotected
calculation gap. Submission reservations remain conservative; actual fill totals
are reported separately. No architecture ADR is required for these local fixes.

## Official references

- [Pine v6 migration](https://www.tradingview.com/pine-script-docs/migration-guides/to-pine-version-6/)
- [Strategies and broker emulator](https://www.tradingview.com/pine-script-docs/concepts/strategies/)
- [Repainting](https://www.tradingview.com/pine-script-docs/concepts/repainting/)
- [Plots and display](https://www.tradingview.com/pine-script-docs/visuals/plots/)
