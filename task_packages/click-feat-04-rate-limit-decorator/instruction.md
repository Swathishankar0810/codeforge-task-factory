# Feature Requirement: Command Invocation Rate-Limiting Decorator in Click

## Background & Objectives
CLI commands communicating with rate-limited upstream APIs (such as payment gateways or cloud providers) often need local rate-limiting guards to prevent accidental burst throttling or denial of service during automation loops.

Implement a `@click.rate_limit(max_calls, period)` decorator in `click/decorators.py`.

## Functional Requirements
1. **Decorator Signature**:
   - `click.rate_limit(max_calls: int, period: float)`:
     - `max_calls`: Maximum allowable invocations within the rolling window.
     - `period`: Duration of the rolling window in seconds (float).

2. **Execution Guard**:
   - Wrap the command callback so that it maintains a rolling timestamp record of recent invocations.
   - If the number of calls within `period` exceeds `max_calls`:
     - Raise a `click.ClickException(f"Rate limit exceeded: maximum {max_calls} calls per {period}s.")`.

3. **Context Sensitivity**:
   - Rate limit state should be stored per command function so separate commands have independent rate budgets.

4. **Export**:
   - Export `rate_limit` in `click/__init__.py`.
