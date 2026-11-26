import click
from click.testing import CliRunner

def test_command_invoked_via_alias():
    runner = CliRunner()

    @click.group()
    def cli():
        pass

    @cli.command("checkout", aliases=["co"])
    def checkout():
        click.echo("Switched branch.")

    # Call via primary
    r1 = runner.invoke(cli, ["checkout"])
    assert r1.exit_code == 0
    assert "Switched branch." in r1.output

    # Call via alias
    r2 = runner.invoke(cli, ["co"])
    assert r2.exit_code == 0
    assert "Switched branch." in r2.output

def test_command_multiple_aliases():
    runner = CliRunner()

    @click.group()
    def cli():
        pass

    @cli.command("status", aliases=["st", "stat"])
    def status():
        click.echo("Working tree clean.")

    for alias in ["st", "stat"]:
        r = runner.invoke(cli, [alias])
        assert r.exit_code == 0
        assert "Working tree clean." in r.output

def test_group_help_shows_aliases():
    runner = CliRunner()

    @click.group()
    def cli():
        pass

    @cli.command("checkout", aliases=["co"])
    def checkout():
        """Switch branches."""
        pass

    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "checkout (co)" in result.output
