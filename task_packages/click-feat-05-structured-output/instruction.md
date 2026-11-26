# Feature Requirement: Structured Output Serialization Decorator in Click

## Background & Objectives
Modern CLI applications (like `docker`, `aws`, `gh`) need to support human-readable text output for terminal users as well as machine-readable JSON/YAML output for CI/CD pipelines.

Implement a `@click.structured_output(default_format='text')` decorator in `click/decorators.py`.

## Functional Requirements
1. **Decorator & Flag Injection**:
   - `click.structured_output(default_format="text")`:
     - Adds a CLI option `--output-format` with choices `("text", "json")` to the decorated command.
     - Defaults to `default_format`.

2. **Output Handling**:
   - When the command callback returns a Python `dict` or `list`:
     - If `--output-format` is `"json"`: format the return value as formatted JSON (`json.dumps(..., indent=2)`) and echo it to stdout.
     - If `--output-format` is `"text"`: format standard key-value lines or repr.
   - If the callback returns `None` or string, pass it through directly.

3. **Export**:
   - Export `structured_output` in `click/__init__.py`.
