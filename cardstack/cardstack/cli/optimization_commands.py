import typer
from rich.console import Console
from rich.table import Table
from cardstack.services.optimization_service import OptimizationService
from cardstack.services.milestone_service import MilestoneService
from cardstack.core.database import SessionLocal
from typing import Optional

app = typer.Typer(help="Optimize your rewards")
console = Console()

@app.command("optimize")
def optimize_purchase(category: str, amount: float):
    """Find the best card for a specific purchase."""
    db = SessionLocal()
    service = OptimizationService(db)
    
    with console.status("[bold green]Calculating best strategy..."):
        rec = service.recommend_card(amount, category)
        
    if not rec:
        console.print("[yellow]No active cards found. Add a card first![/yellow]")
        return
        
    console.print(f"\n[bold green]Recommendation: Use {rec.card_name}[/bold green]")
    console.print(f"Expected Base Rewards: [cyan]₹{rec.expected_rewards:,.2f}[/cyan]")
    console.print(f"Reasoning: [dim]{rec.reasoning}[/dim]")
    console.print(f"Effective Return Rate: [bold magenta]{rec.effective_rate:.2f}%[/bold magenta]\n")
    
    db.close()

@app.command("milestones")
def list_milestones(card_id: Optional[int] = typer.Option(None, "--card-id")):
    """Track progress towards spending milestones."""
    db = SessionLocal()
    m_service = MilestoneService(db)
    
    # This is a bit simplified - in reality we'd loop through all cards if card_id is None
    # For now, let's just show for all if card_id is None
    from cardstack.core.models import Card
    cards = db.query(Card).all() if card_id is None else [db.query(Card).get(card_id)]
    
    table = Table(title="Milestone Tracker")
    table.add_column("Card", style="cyan")
    table.add_column("Milestone", style="white")
    table.add_column("Progress", style="magenta")
    table.add_column("Remaining", style="yellow")
    table.add_column("Status")

    for card in cards:
        if not card: continue
        progress_list = m_service.get_milestone_progress(card.id)
        for p in progress_list:
            m = p["milestone"]
            pct = p["progress_pct"]
            filled = int(pct / 10)
            progress_bar = "█" * filled + "░" * (10 - filled)
            
            table.add_row(
                card.name,
                m.reward_description,
                f"{progress_bar} {pct:.1f}%",
                f"₹{p['remaining']:,.2f}",
                "[green]ACHIEVED[/green]" if pct >= 100 else "[blue]IN PROGRESS[/blue]"
            )
            
    console.print(table)
    db.close()
