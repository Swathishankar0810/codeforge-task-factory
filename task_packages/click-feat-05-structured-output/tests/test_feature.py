import json
import click
from click.testing import CliRunner

def test_structured_output_json_format():
    runner = CliRunner()

    @click.command()
    @click.structured_output()
    def cli():
        return {"status": "ok", "items_count": 42}

    res = runner.invoke(cli, ["--output-format", "json"])
    assert res.exit_code == 0
    parsed = json.loads(res.output)
    assert parsed["status"] == "ok"
    assert parsed["items_count"] == 42

def test_structured_output_text_format():
    runner = CliRunner()

    @click.command()
    @click.structured_output()
    def cli():
        return {"user": "alice", "role": "admin"}

    res = runner.invoke(cli, ["--output-format", "text"])
    assert res.exit_code == 0
    assert "user: alice" in res.output or "alice" in res.output
