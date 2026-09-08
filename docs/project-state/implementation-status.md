# Implementation status

Updated: 2026-09-08

## Current slice

Pre-publication hardening of the Regime and Execution engines, version 0.0.2.
The initial source files were untracked. The user authorized committing and pushing
this hardened research baseline on 2026-09-08; publication does not certify trading readiness.
The sibling tcv-signals and tcv-probability repositories are outside its scope.

Implemented: symmetric current-direction persistence, history readiness, immutable
preset mapping for Pine v6 lengths, next-close arming/expiry, entry-attached fixed
tick brackets, bounded inputs, true ATR percentile rank, PB data readiness,
illustrative trading costs, standard-chart enforcement, fill-based total/labels,
submission-limit labeling, Data Window diagnostics and confirmed regime alerts.

Local verification: 12 regression tests pass. This includes exhaustive direction
symmetry over 243 five-bar windows at five persistence thresholds, source-extracted
arming scenarios and risk tick calculations.

User-provided TradingView screenshots show the Regime Engine rendering on Coinbase
BTCUSD 4H in Conservative mode (20/60, persistence 4 of 5), and the Execution Engine
v0.0.2 rendering and generating simulated trades on Coinbase BTCUSD 12H in Moderate,
Long only mode (20/60, persistence 2 of 5). The strategy HUD reports 197 entries.
These are user-observed smoke checks, not an independently inspected compiler log,
full source comparison, or broker-emulator replay validation. See the acceptance
record for the remaining checks. Do not label this version fully TradingView-validated
or production-ready.

## Next

Complete [TradingView acceptance](../hardening-validation.md), resolve any compiler
or broker-emulator findings, and record evidence before a validated release. Calibrate fees,
slippage and thresholds against intended instruments; old backtests are superseded.
Evaluate performance separately with holdout data. Confirm the actual Git publication
result from repository history and the session closeout.

Candidate follow-on slice: a plain-language explanation panel for regime, strength,
volatility and entry blockers. Historical outcome estimates need an explicit outcome,
horizon, sample count, and validation; the existing PB score is not a probability.
