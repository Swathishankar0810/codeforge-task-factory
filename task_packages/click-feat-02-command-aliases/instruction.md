# Feature Requirement: Hierarchical Subcommand Aliasing in Click Groups

## Background & Objectives
CLI applications with multi-level commands (e.g., `git`, `kubectl`, `npm`) frequently provide aliases for developer convenience (such as `checkout` -> `co` or `branch` -> `br`). Currently, Click's `Group` only maps commands under a single primary name.

Implement native support for command aliases in `click.Group` in `click/core.py`.

## Functional Requirements
1. **Alias Registration**:
   - Update `Group.command(...)` and `Group.add_command(...)` to accept an optional `aliases: Optional[List[str]] = None` argument.
   - Maintain an internal mapping `self._aliases: Dict[str, str]` mapping each alias to its primary command name.

2. **Command Resolution**:
   - Update `Group.get_command(ctx, cmd_name)`:
     - First look up `cmd_name` in primary commands.
     - If not found, check `self._aliases`. If present, resolve and return the target command.

3. **Help Documentation**:
   - In `Group.format_commands(ctx, formatter)`:
     - When listing commands, if a command has registered aliases, display them next to the primary name: e.g. `checkout (co, chk)`.
     - Do not list alias names as separate duplicate rows in the command table.

4. **Regression Safety**:
   - Groups without aliases must retain identical behavior.
   - Existing Click regression test suite must pass 100%.
