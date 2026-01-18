import typer
from rich.console import Console
from rich.markdown import Markdown
from cardstack.agent.agent_core import CardStackAgent
import sys

app = typer.Typer(help="Interact with the AI Agent")
console = Console()

@app.command("chat")
def agent_chat():
    """Start a conversational chat session with the AI agent."""
    try:
        agent = CardStackAgent()
        console.print("[bold green]Agent initialized. How can I help you today? (Type 'exit' to quit)[/bold green]")
        
        while True:
            query = console.input("[bold blue]You:[/bold blue] ")
            if query.lower() in ["exit", "quit", "bye"]:
                break
                
            with console.status("[dim]Agent is thinking..."):
                response = agent.chat_query(query)
                
            console.print("\n[bold magenta]Agent:[/bold magenta]")
            console.print(Markdown(response))
            console.print("-" * 20)
            
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")

@app.command("analyze")
def agent_analyze():
    """Get an AI-powered analysis of your spending and recommendations."""
    try:
        agent = CardStackAgent()
        with console.status("[bold green]Analyzing your portfolio..."):
            analysis = agent.analyze_spending()
            
        console.print(Markdown(analysis))
        
    except Exception as e:
        console.print(f"[bold red]Error: {e}[/bold red]")
