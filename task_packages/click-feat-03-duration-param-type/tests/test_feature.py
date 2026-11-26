from datetime import timedelta
import click
from click.testing import CliRunner

def test_duration_seconds_and_minutes():
    runner = CliRunner()

    @click.command()
    @click.option("--timeout", type=click.DURATION)
    def cli(timeout):
        assert isinstance(timeout, timedelta)
        click.echo(f"seconds={timeout.total_seconds()}")

    res = runner.invoke(cli, ["--timeout", "45s"])
    assert res.exit_code == 0
    assert "seconds=45.0" in res.output

    res2 = runner.invoke(cli, ["--timeout", "2m"])
    assert res2.exit_code == 0
    assert "seconds=120.0" in res2.output

def test_duration_combined_units():
    runner = CliRunner()

    @click.command()
    @click.option("--ttl", type=click.DURATION)
    def cli(ttl):
        assert isinstance(ttl, timedelta)
        click.echo(f"ttl={ttl.total_seconds()}")

    res = runner.invoke(cli, ["--ttl", "1h30m"])
    assert res.exit_code == 0
    assert "ttl=5400.0" in res.output

def test_duration_invalid_format_fails():
    runner = CliRunner()

    @click.command()
    @click.option("--poll", type=click.DURATION)
    def cli(poll):
        pass

    res = runner.invoke(cli, ["--poll", "invalid_time"])
    assert res.exit_code != 0
    assert "is not a valid duration" in res.output
