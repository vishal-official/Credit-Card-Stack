import typer
from rich.console import Console
from cardstack.core.database import init_db
from cardstack.core.config import config
import os

app = typer.Typer(
    name="cardstack",
    help="Intelligent Credit Card Management System",
    add_completion=False,
)

console = Console()

# Import command modules
from cardstack.cli import (
    card_commands,
    spending_commands,
    optimization_commands,
    family_commands,
    agent_commands
)

@app.command()
def init(interactive: bool = typer.Option(False, "--interactive", help="Run interactive setup")):
    """Initialize CardStack database and configuration."""
    console.print("[bold green]Initializing CardStack...[/bold green]")
    
    # Create config directory if it doesn't exist
    config_dir = os.path.expanduser("~/.cardstack")
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)
        console.print(f"Created config directory: {config_dir}")

    # Initialize DB
    init_db()
    console.print("[bold blue]Database initialized.[/bold blue]")
    
    if interactive:
        console.print("Interactive setup not yet implemented.")
    
    console.print("[bold green]Setup complete![/bold green]")

@app.callback()
def callback():
    """
    CardStack: Maximize your credit card rewards with AI.
    """
    pass

# Add subcommands
app.add_typer(card_commands.app, name="card")
app.add_typer(spending_commands.app, name="spending")
app.add_typer(optimization_commands.app, name="optimize")
app.add_typer(agent_commands.app, name="agent")
app.add_typer(family_commands.app, name="family")

if __name__ == "__main__":
    app()
