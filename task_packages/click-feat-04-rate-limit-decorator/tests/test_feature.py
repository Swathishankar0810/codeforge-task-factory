import click
from click.testing import CliRunner

def test_rate_limit_allows_under_threshold():
    runner = CliRunner()

    @click.command()
    @click.rate_limit(max_calls=3, period=10.0)
    def cli():
        click.echo("ok")

    for _ in range(3):
        res = runner.invoke(cli)
        assert res.exit_code == 0
        assert "ok" in res.output

def test_rate_limit_blocks_excessive_calls():
    runner = CliRunner()

    @click.command()
    @click.rate_limit(max_calls=2, period=60.0)
    def cli():
        click.echo("success")

    # 1st call
    res1 = runner.invoke(cli)
    assert res1.exit_code == 0

    # 2nd call
    res2 = runner.invoke(cli)
    assert res2.exit_code == 0

    # 3rd call must exceed limit
    res3 = runner.invoke(cli)
    assert res3.exit_code != 0
    assert "Rate limit exceeded" in res3.output
