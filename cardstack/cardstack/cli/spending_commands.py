import typer
import questionary
from rich.console import Console
from rich.table import Table
from cardstack.services.transaction_service import TransactionService
from cardstack.services.statement_parser import StatementParser
from cardstack.core.database import SessionLocal
from typing import Optional
from datetime import datetime, timedelta
import plotext as plt

app = typer.Typer(help="Analyze your spending")
console = Console()

@app.command("import")
def import_statement(
    file_path: str, 
    card_id: int = typer.Option(..., "--card-id", help="Card ID to associate transactions with")
):
    """Import transactions from a CSV statement."""
    db = SessionLocal()
    transaction_service = TransactionService(db)
    parser = StatementParser()
    
    try:
        # For simplicity in this demo, we'll assume a standard mapping or ask the user
        console.print(f"Reading {file_path}...")
        
        # In a real app, we'd detect columns or let the user pick
        # For now, let's ask for common column names
        col_date = questionary.text("Date column name:", default="Date").ask()
        col_merchant = questionary.text("Merchant/Description column name:", default="Description").ask()
        col_amount = questionary.text("Amount column name:", default="Amount").ask()
        
        col_map = {"date": col_date, "merchant": col_merchant, "amount": col_amount}
        
        transactions_data = parser.parse_csv(file_path, card_id, col_map)
        
        for t_data in transactions_data:
            transaction_service.add_transaction(**t_data)
            
        console.print(f"[bold green]Successfully imported {len(transactions_data)} transactions![/bold green]")
        
    except Exception as e:
        console.print(f"[bold red]Error importing statement: {e}[/bold red]")
    finally:
        db.close()

@app.command("breakdown")
def category_breakdown(days: int = typer.Option(30, "--period", help="Number of days to look back")):
    """Show spending breakdown by category."""
    db = SessionLocal()
    service = TransactionService(db)
    
    start_date = datetime.now() - timedelta(days=days)
    transactions = service.get_transactions(period_start=start_date)
    
    if not transactions:
        console.print("[yellow]No transactions found for this period.[/yellow]")
        return

    summary = {}
    for t in transactions:
        summary[t.category] = summary.get(t.category, 0) + t.amount
        
    table = Table(title=f"Spending Breakdown (Last {days} days)")
    table.add_column("Category", style="cyan")
    table.add_column("Amount", style="magenta", justify="right")
    
    total = sum(summary.values())
    for cat, amt in sorted(summary.items(), key=lambda x: x[1], reverse=True):
        table.add_row(cat, f"₹{amt:,.2f}")
    
    table.add_section()
    table.add_row("Total", f"₹{total:,.2f}", style="bold")
    
    console.print(table)
    db.close()

@app.command("chart")
def spending_chart(days: int = typer.Option(30, "--period", help="Number of days to look back")):
    """Show spending chart in the terminal."""
    db = SessionLocal()
    service = TransactionService(db)
    
    start_date = datetime.now() - timedelta(days=days)
    transactions = service.get_transactions(period_start=start_date)
    
    if not transactions:
        console.print("[yellow]No transactions found for this period.[/yellow]")
        return

    summary = {}
    for t in transactions:
        summary[t.category] = summary.get(t.category, 0) + float(t.amount)
        
    categories = list(summary.keys())
    values = list(summary.values())
    
    plt.clear_data()
    plt.bar(categories, values)
    plt.title(f"Spending by Category (Last {days} days)")
    plt.xlabel("Category")
    plt.ylabel("Amount (INR)")
    plt.show()
    
    db.close()
