import typer
from rich.console import Console
from rich.table import Table
from cardstack.services.family_service import FamilyService
from cardstack.core.database import SessionLocal

app = typer.Typer(help="Manage family accounts")
console = Console()

@app.command("add-member")
def add_member(name: str, relationship: str = typer.Option(None, "--relationship")):
    """Add a family member."""
    db = SessionLocal()
    service = FamilyService(db)
    member = service.add_member(name, relationship)
    console.print(f"[bold green]Family member '{member.name}' added with ID {member.id}.[/bold green]")
    db.close()

@app.command("dashboard")
def family_dashboard():
    """Show family-wide overview."""
    db = SessionLocal()
    service = FamilyService(db)
    data = service.get_family_dashboard_data()
    
    table = Table(title="Family Dashboard")
    table.add_column("Member", style="cyan")
    table.add_column("Relationship", style="dim")
    table.add_column("Cards Managed", style="magenta")
    
    for item in data:
        m = item["member"]
        table.add_row(m.name, m.member_relationship or "N/A", str(item["card_count"]))
        
    console.print(table)
    db.close()

@app.command("assign")
def assign_card(card_id: int, member_id: int):
    """Assign a card to a family member."""
    db = SessionLocal()
    service = FamilyService(db)
    card = service.assign_card_to_member(card_id, member_id)
    if card:
        console.print(f"[bold green]Card '{card.name}' assigned to member ID {member_id}.[/bold green]")
    else:
        console.print(f"[bold red]Card ID {card_id} not found.[/bold red]")
    db.close()
