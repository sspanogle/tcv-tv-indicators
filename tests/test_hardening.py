"""Exercise selected actual Pine expressions/control flow, NOT a Pine compiler.

The adapter supports only the tiny Python-compatible subset used below.
TradingView compilation, ta.* semantics, rollback and fills require live checks.
"""
import itertools
import math
from pathlib import Path
import re
from types import SimpleNamespace
import unittest

ROOT = Path(__file__).resolve().parents[1]
REGIME = (ROOT / "TCV_Regime_Engine_v0.0.2.pine").read_text()
EXECUTION = (ROOT / "TCV_Execution_Engine_v0.0.2.pine").read_text()


def expression(source):
    """Translate a top-level Pine ternary, including right-associated branches."""
    source = source.strip()
    if "?" in source:
        condition, rest = source.split("?", 1)
        yes, no = rest.split(":", 1)
        return f"({expression(yes)} if {condition} else {expression(no)})"
    return re.sub(r"\bna\b", "None", source)


def helper(source, name):
    match = re.search(rf"^{name}\((.*?)\) => (.+)$", source, re.M)
    assert match, name
    pine_math = SimpleNamespace(max=max, ceil=math.ceil,
                                round=lambda value: math.floor(value + 0.5))
    return eval(f"lambda {match[1]}: {expression(match[2])}", {"math": pine_math})


class ArmMachine:
    """Run the source's if/else arm block; retain only its two persistent fields."""
    def __init__(self):
        self.direction = 0
        self.bar = None
        start = EXECUTION.index("if confirmed\n", EXECUTION.index("var int armed_direction"))
        end = EXECUTION.index("// loss/profit", start)
        lines = []
        for line in EXECUTION[start:end].splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("//"):
                continue
            indent = line[:len(line) - len(line.lstrip())]
            if stripped.startswith("else if "):
                stripped = "elif " + stripped[8:] + ":"
            elif stripped.startswith("if ") or stripped == "else":
                stripped += ":"
            else:
                key, value = stripped.split(":=", 1)
                stripped = key + "= " + expression(value)
            lines.append(indent + stripped)
        self.code = compile("\n".join(lines), "<actual Pine arm block>", "exec")

    def step(self, bar, *, direction=0, allowed=0, confirmed=True,
             in_position=False, next_bar=True):
        context = dict(armed_direction=self.direction, armed_bar=self.bar,
                       bar_index=bar, confirmed=confirmed, in_pos=in_position,
                       use_next_bar=next_bar, long_trigger=direction == 1,
                       short_trigger=direction == -1, long_allowed=allowed == 1,
                       short_allowed=allowed == -1, submit_long=False,
                       submit_short=False, armedDue=helper(EXECUTION, "armedDue"))
        exec(self.code, context)
        self.direction, self.bar = context["armed_direction"], context["armed_bar"]
        return (1 if context["submit_long"] else
                -1 if context["submit_short"] else 0)


class HardeningTests(unittest.TestCase):
    def test_regime_regression_examples(self):
        for source in (REGIME, EXECUTION):
            rule = helper(source, "regimeCandidate")
            self.assertEqual(rule(-1, 1, 4, 1), -1)
            self.assertEqual(rule(-1, 2, 3, 2), -1)
            self.assertEqual(rule(1, 3, 2, 2), 1)
            self.assertEqual(rule(0, 2, 2, 2), 0)
            self.assertEqual(rule(-1, 4, 1, 2), 0)

    def test_all_five_bar_windows_are_symmetric_and_confirm_current_side(self):
        rules = [helper(s, "regimeCandidate") for s in (REGIME, EXECUTION)]
        for window in itertools.product((-1, 0, 1), repeat=5):
            for threshold in range(1, 6):
                up, down = window.count(1), window.count(-1)
                results = [rule(window[-1], up, down, threshold) for rule in rules]
                self.assertEqual(results[0], results[1])
                for rule, result in zip(rules, results):
                    self.assertEqual(result, -rule(-window[-1], down, up, threshold))
                    self.assertIn(result, (0, window[-1]))
                    if result:
                        self.assertGreaterEqual(window.count(result), threshold)

    def test_next_close_does_not_submit_on_arming_bar(self):
        for direction in (-1, 1):
            machine = ArmMachine()
            self.assertEqual(machine.step(100, direction=direction, allowed=direction), 0)
            self.assertEqual(machine.step(101, allowed=direction), direction)
            self.assertEqual(machine.step(102, allowed=direction), 0)

    def test_arm_cancels_on_gate_failure_or_direction_change(self):
        for direction in (-1, 1):
            for allowed in (0, -direction):
                machine = ArmMachine()
                machine.step(100, direction=direction, allowed=direction)
                self.assertEqual(machine.step(101, allowed=allowed), 0)
                self.assertEqual(machine.step(102, allowed=direction), 0)

    def test_stale_arm_expires(self):
        machine = ArmMachine()
        machine.step(100, direction=1, allowed=1)
        self.assertEqual(machine.step(102, allowed=1), 0)

    def test_unconfirmed_bar_cannot_arm_or_execute(self):
        machine = ArmMachine()
        self.assertEqual(machine.step(100, direction=1, allowed=1, confirmed=False), 0)
        self.assertEqual(machine.direction, 0)
        machine.step(100, direction=1, allowed=1)
        self.assertEqual(machine.step(101, allowed=1, confirmed=False), 0)
        self.assertEqual(machine.step(101, allowed=1), 1)

    def test_open_position_cancels_arm(self):
        machine = ArmMachine()
        machine.step(100, direction=1, allowed=1)
        self.assertEqual(machine.step(101, allowed=1, in_position=True), 0)
        self.assertEqual(machine.direction, 0)

    def test_on_close_submits_immediately(self):
        for side in (-1, 1):
            self.assertEqual(ArmMachine().step(100, direction=side, allowed=side,
                                               next_bar=False), side)

    def test_tick_rounding_is_positive_and_does_not_understate_stop(self):
        stop = helper(EXECUTION, "riskTicks")
        target = helper(EXECUTION, "targetTicks")
        self.assertEqual(stop(1.23, 2, 0.01), 246)
        self.assertEqual(target(246, 2), 492)
        for atr, multiplier, tick in itertools.product((0.000001, 1.23, 100),
                                                       (0.1, 2, 100),
                                                       (0.00001, 0.01, 0.25)):
            distance = stop(atr, multiplier, tick)
            self.assertGreaterEqual(distance, 1)
            self.assertGreaterEqual(distance * tick + 1e-10, atr * multiplier)
            self.assertGreaterEqual(target(distance, 0.1), 1)

    def test_brackets_are_attached_to_both_submission_paths(self):
        # Structural guard: actual broker-emulator behavior still needs TradingView.
        for side in ("L", "S"):
            self.assertRegex(EXECUTION, rf'strategy.entry\("{side}"[^\n]*\)\n\s+strategy.exit\("{side}-X", from_entry="{side}", loss=stop_ticks, profit=target_ticks\)')
        self.assertEqual(EXECUTION.count("strategy.exit("), 2)
        self.assertNotIn("strategy.position_avg_price", EXECUTION)

    def test_missing_factor_blocks_only_when_enabled_and_weighted(self):
        rule = re.search(r"^score_ready = (.+)$", EXECUTION, re.M)[1]
        defaults = dict(use_pb_adx=True, use_pb_atr_pctile=True,
                        use_pb_volume=True, use_pb_depth=True,
                        w_adx=1, w_atr=1, w_vol=1, w_depth=1,
                        adx_val=25, atr_pctile=60, volume_ready=True,
                        risk_ready=True, na=lambda value: value is None)
        self.assertTrue(eval(rule, defaults.copy()))
        for field, missing, toggle, weight in (
            ("adx_val", None, "use_pb_adx", "w_adx"),
            ("atr_pctile", None, "use_pb_atr_pctile", "w_atr"),
            ("volume_ready", False, "use_pb_volume", "w_vol"),
            ("risk_ready", False, "use_pb_depth", "w_depth"),
        ):
            values = dict(defaults, **{field: missing})
            self.assertFalse(eval(rule, values.copy()))
            self.assertTrue(eval(rule, dict(values, **{toggle: False})))
            self.assertTrue(eval(rule, dict(values, **{weight: 0})))

    def test_data_window_and_version_contract(self):
        self.assertNotIn("hline(", REGIME)
        for line in REGIME.splitlines():
            if line.startswith("plot("):
                self.assertIn("display=display.data_window", line)
        for source in (REGIME, EXECUTION):
            self.assertTrue(source.startswith("//@version=6"))
            self.assertIn("ta.percentrank(", source)
            self.assertNotIn("fast_len        :=", source)


if __name__ == "__main__":
    unittest.main()
