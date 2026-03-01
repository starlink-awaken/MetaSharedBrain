import click


@click.group()
def cli():
    pass


@cli.command()
def status():
    click.echo("UI-1 System Status: ONLINE")


@cli.command()
def version():
    click.echo("UI-1 Version: 1.0.0")


if __name__ == "__main__":
    cli()
