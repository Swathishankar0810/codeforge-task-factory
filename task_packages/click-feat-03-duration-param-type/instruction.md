# Feature Requirement: Add Duration ParamType to Click

## Background & Objectives
CLI commands that control timeouts, polling intervals, cache expirations, and sleep periods frequently accept human-friendly duration strings like `"30s"`, `"15m"`, `"2h"`, or `"1d"`. Currently, developers must manually parse strings or accept raw float seconds.

Implement a native `Duration` parameter type in `click/types.py` that converts duration strings into Python `datetime.timedelta` instances.

## Functional Requirements
1. **Duration Class Definition**:
   - Subclass `click.ParamType` as `click.DurationParamType`.
   - Expose singleton instance as `click.DURATION` and class as `click.Duration`.
   - Has `name = "duration"`.

2. **Parsing Rules**:
   - Accepts strings composed of one or more `<number><unit>` components:
     - `s` or `sec`: seconds
     - `m` or `min`: minutes
     - `h` or `hr`: hours
     - `d` or `day`: days
   - Case-insensitive (e.g. `"10S"`, `"5M"`).
   - Can combine units: e.g. `"1h30m"` -> `timedelta(hours=1, minutes=30)`.
   - Pure numeric strings (e.g. `"60"`) are treated as seconds by default.
   - If input is already a `datetime.timedelta`, return it unchanged.

3. **Validation & Errors**:
   - Invalid syntax (e.g. `"hello"`, `"10x"`, `"-5s"`) must raise `self.fail(f"'{value}' is not a valid duration.", param, ctx)`.

4. **Integration**:
   - Export `Duration` and `DURATION` in `click/__init__.py`.
   - Ensure all existing `click.types` tests continue to pass.
