import warnings
import click
from click.testing import CliRunner

def test_deprecated_option_emits_warning():
    runner = CliRunner()

    @click.command()
    @click.option("--old-flag", deprecated=True, is_flag=True)
    def cli(old_flag):
        click.echo(f"flag={old_flag}")

    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always")
        result = runner.invoke(cli, ["--old-flag"])
        assert result.exit_code == 0
        assert "flag=True" in result.output
        assert any("Option 'old_flag' is deprecated" in str(w.message) for w in recorded)

def test_deprecated_option_with_custom_reason():
    runner = CliRunner()

    @click.command()
    @click.option("--legacy-token", deprecated="Use --auth-bearer instead")
    def cli(legacy_token):
        click.echo(f"token={legacy_token}")

    with warnings.catch_warnings(record=True) as recorded:
        warnings.simplefilter("always")
        result = runner.invoke(cli, ["--legacy-token", "abc123xyz"])
        assert result.exit_code == 0
        assert any("Use --auth-bearer instead" in str(w.message) for w in recorded)

def test_deprecated_option_appends_to_help():
    runner = CliRunner()

    @click.command()
    @click.option("--legacy", deprecated=True, help="Legacy mode.")
    def cli(legacy):
        pass

    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "--legacy" in result.output
    assert "[Deprecated]" in result.output
