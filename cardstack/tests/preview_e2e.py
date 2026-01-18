import os
import shutil
from pathlib import Path
from cardstack.core.database import init_db, SessionLocal
from cardstack.services.card_service import CardService
from cardstack.services.transaction_service import TransactionService
from cardstack.services.family_service import FamilyService
from cardstack.services.milestone_service import MilestoneService
from cardstack.services.optimization_service import OptimizationService
from cardstack.core.models import Card, Member, Transaction
from datetime import datetime, timedelta
from rich.console import Console

console = Console()

def run_e2e_preview():
    # 1. Setup temporary environment
    preview_dir = Path("./preview_data")
    if preview_dir.exists():
        shutil.rmtree(preview_dir)
    preview_dir.mkdir()
    
    db_path = preview_dir / "preview_cardstack.db"
    os.environ["DATABASE_URL"] = f"sqlite:///{db_path}"
    
    console.rule("[bold cyan]CardStack E2E Preview[/bold cyan]")
    
    # 2. Initialize Database
    console.print("[yellow]Phase 1: Initializing Database...[/yellow]")
    init_db()
    db = SessionLocal()
    
    card_service = CardService(db)
    trans_service = TransactionService(db)
    family_service = FamilyService(db)
    m_service = MilestoneService(db)
    opt_service = OptimizationService(db)
    
    # 3. Add Family Members
    console.print("[yellow]Phase 2: Setting up Family...[/yellow]")
    dad = family_service.add_member("Vishal", "Self")
    mom = family_service.add_member("Priya", "Spouse")
    
    # 4. Add Cards
    console.print("[yellow]Phase 3: Adding Credit Cards...[/yellow]")
    infinia = card_service.add_card(
        name="HDFC Infinia", 
        issuer="HDFC", 
        card_type="Visa Infinite", 
        credit_limit=1000000.0,
        base_reward_rate=3.3,
        member_id=dad.id
    )
    card_service.add_reward_category(infinia.id, "Dining", 10.0) # 10% on Dining
    
    axis_atlas = card_service.add_card(
        name="Axis Atlas", 
        issuer="Axis", 
        card_type="Visa Signature", 
        credit_limit=500000.0,
        base_reward_rate=2.0,
        member_id=mom.id
    )
    
    # 5. Add Milestones
    console.print("[yellow]Phase 4: Setting up Milestones...[/yellow]")
    m_service.add_milestone(
        infinia.id, 
        threshold_amount=100000.0, 
        reward_description="10,000 Bonus Points",
        reward_value=10000.0,
        period_type="Quarterly",
        period_start=datetime.now() - timedelta(days=30),
        period_end=datetime.now() + timedelta(days=60)
    )
    
    # 6. Mock Transactions
    console.print("[yellow]Phase 5: Importing Mock Transactions...[/yellow]")
    trans_service.add_transaction(infinia.id, datetime.now() - timedelta(days=2), "Zomato", 4500.0, "Dining")
    trans_service.add_transaction(axis_atlas.id, datetime.now() - timedelta(days=5), "Indigo Airlines", 15000.0, "Travel")
    
    # 7. Run Optimization
    console.print("[yellow]Phase 6: Testing Optimization Engine...[/yellow]")
    purchase_amt = 50000.0
    category = "Dining"
    rec = opt_service.recommend_card(purchase_amt, category)
    
    console.print(f"\n[bold green]Preview Goal:[/bold green] Best card for ₹{purchase_amt} in '{category}'")
    console.print(f"Result: [bold magenta]{rec.card_name}[/bold magenta]")
    console.print(f"Reasoning: {rec.reasoning}")
    console.print(f"Effective Rate: {rec.effective_rate:.2f}%\n")
    
    # 8. Report Breakdown
    console.print("[yellow]Phase 7: Generating Spending Breakdown...[/yellow]")
    breakdown = trans_service.get_spending_by_category()
    for cat, amt in breakdown.items():
        console.print(f" - {cat}: ₹{amt:,.2f}")
    
    # 9. Clean up
    db.close()
    console.rule("[bold green]Preview Complete[/bold green]")
    console.print("[dim]Note: Preview used a temporary SQLite database at " + str(db_path) + "[/dim]")

if __name__ == "__main__":
    run_e2e_preview()
