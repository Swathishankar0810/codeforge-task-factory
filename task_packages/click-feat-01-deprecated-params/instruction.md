# Feature Requirement: Add Deprecated Parameter Support to Click

## Background & Objectives
In evolving command-line tools, developers often retire specific CLI options while maintaining backward compatibility for older automation scripts. Currently, Click supports `deprecated=True` on `Command` objects, but individual `Option` or `Argument` parameters cannot be marked as deprecated.

Implement first-class support for deprecating CLI parameters in `click/core.py`.

## Functional Requirements
1. **Parameter Deprecation Property**:
   - Update `click.Parameter` and `click.Option` to accept a new keyword argument: `deprecated: Union[bool, str] = False`.
   - Store this on `self.deprecated`.

2. **Runtime Warning Dispatch**:
   - In `Parameter.handle_parse_result` or `Parameter.process_value`, when a deprecated parameter is provided in `opts` or `args` (i.e. explicitly supplied by the caller, not defaulted):
     - Emit a Python `FutureWarning` warning using `warnings.warn(...)`.
     - If `deprecated is True`: message must be `"Option '{param.name}' is deprecated."`.
     - If `deprecated` is a string message: message must be `"Option '{param.name}' is deprecated: {deprecated}"`.

3. **Help Formatting**:
   - In `Option.get_help_record(ctx)`, if `self.deprecated`:
     - Append `" [Deprecated]"` to the option's help string before returning the `(opt_str, help_str)` tuple.

4. **Backward Compatibility**:
   - Undeprecated parameters must behave identically to before.
   - All existing Click regression tests must continue to pass without error.
