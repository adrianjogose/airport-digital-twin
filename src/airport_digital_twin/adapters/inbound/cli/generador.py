import typer

from src.airport_digital_twin.bootstrap.container import get_demo_use_case

app = typer.Typer()

@app.command()
def demo() -> None:
    typer.echo("Iniciando Demo Pipeline...")
    results = get_demo_use_case().execute()
    typer.echo(f"Resultados: {results}")

if __name__ == "__main__":
    app()
