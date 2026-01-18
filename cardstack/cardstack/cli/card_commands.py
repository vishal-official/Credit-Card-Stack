import typer
import questionary
from rich.console import Console
from rich.table import Table
from cardstack.services.card_service import CardService
from cardstack.core.database import SessionLocal
from typing import Optional
from datetime import datetime

app = typer.Typer(help="Manage your credit cards")
console = Console()

@app.command("add")
def add_card(interactive: bool = typer.Option(True, "--interactive/--no-interactive")):
    """Add a new credit card."""
    db = SessionLocal()
    service = CardService(db)
    
    if interactive:
        name = questionary.text("Card nickname (e.g., 'Primary HDFC'):").ask()
        issuer = questionary.select(
            "Card issuer:",
            choices=["HDFC", "ICICI", "SBI", "Axis", "Amex", "Other"]
        ).ask()
        
        if issuer == "Other":
            issuer = questionary.text("Enter issuer name:").ask()
            
        card_type = questionary.select(
            "Card type:",
            choices=["Visa", "MasterCard", "Amex", "Diners Club", "RuPay"]
        ).ask()
        
        credit_limit = questionary.text(
            "Credit limit (Optional):",
            validate=lambda x: x == "" or (x.replace('.', '', 1).isdigit())
        ).ask()
        credit_limit = float(credit_limit) if credit_limit else None
        
        annual_fee = questionary.text("Annual fee (₹):", validate=lambda x: x.isdigit()).ask()
        annual_fee = float(annual_fee) if annual_fee else 0.0
        
        billing_day = questionary.text("Billing day (1-31):", validate=lambda x: x == "" or (x.isdigit() and 1 <= int(x) <= 31)).ask()
        billing_day = int(billing_day) if billing_day else None

        # Build table for confirmation
        table = Table(title="Confirm Card Details")
        table.add_column("Property", style="cyan")
        table.add_column("Value", style="magenta")
        table.add_row("Name", name)
        table.add_row("Issuer", issuer)
        table.add_row("Type", card_type)
        table.add_row("Limit", str(credit_limit or "N/A"))
        table.add_row("Fee", str(annual_fee))
        table.add_row("Billing Day", str(billing_day or "N/A"))
        
        console.print(table)
        
        if questionary.confirm("Save this card?").ask():
            card = service.add_card(
                name=name,
                issuer=issuer,
                card_type=card_type,
                credit_limit=credit_limit,
                annual_fee=annual_fee,
                billing_day=billing_day
            )
            console.print(f"[bold green]Card '{card.name}' added successfully with ID {card.id}![/bold green]")
    else:
        console.print("[red]Non-interactive add not yet implemented. Please use --interactive[/red]")
    
    db.close()

@app.command("list")
def list_cards(member: Optional[str] = typer.Option(None, "--member", help="Filter by member name")):
    """List all registered cards."""
    db = SessionLocal()
    service = CardService(db)
    cards = service.list_cards(member)
    
    if not cards:
        console.print("[yellow]No cards found.[/yellow]")
        return

    table = Table(title="Your Credit Cards")
    table.add_column("ID", style="dim")
    table.add_column("Name", style="bold")
    table.add_column("Issuer")
    table.add_column("Type")
    table.add_column("Limit")
    table.add_column("Fee")
    table.add_column("Billing Day")

    for card in cards:
        table.add_row(
            str(card.id),
            card.name,
            card.issuer,
            card.card_type or "N/A",
            f"₹{card.credit_limit:,.2f}" if card.credit_limit else "N/A",
            f"₹{card.annual_fee:,.2f}",
            str(card.billing_day or "N/A")
        )
    
    console.print(table)
    db.close()

@app.command("remove")
def remove_card(card_id: int):
    """Remove a credit card by ID."""
    db = SessionLocal()
    service = CardService(db)
    if questionary.confirm(f"Are you sure you want to remove card ID {card_id}?").ask():
        if service.remove_card(card_id):
            console.print(f"[bold green]Card {card_id} removed.[/bold green]")
        else:
            console.print(f"[bold red]Card {card_id} not found.[/bold red]")
    db.close()

@app.command("show")
def show_card(card_id: int):
    """Show detailed info for a card."""
    db = SessionLocal()
    service = CardService(db)
    card = service.get_card(card_id)
    
    if not card:
        console.print(f"[bold red]Card {card_id} not found.[/bold red]")
        return
        
    console.print(f"[bold cyan]Card Details: {card.name}[/bold cyan]")
    # ... display more details later
    db.close()
