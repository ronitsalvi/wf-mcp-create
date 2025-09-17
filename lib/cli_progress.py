"""
CLI Progress Display System
Python equivalent of JavaScript cli-progress.js
Handles terminal-based progress tracking with colors and spinners
"""

import time
from typing import Optional, Dict, Any
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

console = Console()

class CLIProgress:
    """CLI Progress tracker with Rich formatting"""
    
    def __init__(self):
        self.steps = [
            '🔐 Authentication',
            '🆕 Workflow Setup', 
            '🤖 Gemini AI Processing',
            '📊 JSON Parsing',
            '🔧 Dynamic Properties Generation',
            '🆔 UUID Generation',
            '🔄 Workflow Update',
            '🎉 Workflow Approval'
        ]
        
        self.start_time = time.time()
        self.progress = None
        self.task_id = None
    
    def start(self):
        """Start the CLI progress tracking"""
        console.print()
        console.print(Panel.fit(
            "[bold cyan]🚀 Starting MCP Workflow Processing...[/bold cyan]",
            border_style="cyan"
        ))
        console.print()
        
        # Display steps to complete
        console.print("[bold]Steps to complete:[/bold]")
        for i, step in enumerate(self.steps, 1):
            console.print(f"  [dim]{i}. {step}[/dim]")
        console.print()
        
        # Start progress bar
        self.progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            console=console,
            transient=False
        )
        self.progress.start()
        self.task_id = self.progress.add_task("[yellow]Processing...", total=len(self.steps))
    
    def update_step(self, step_index: int, status: str, message: str):
        """Update progress for a specific step"""
        if step_index == -1:
            # Handle special log messages
            if status == 'log':
                console.print(f"[blue]ℹ️  {message}[/blue]")
            elif status == 'failed':
                console.print(f"[red]❌ {message}[/red]")
            return
        
        step_name = self.steps[step_index] if step_index < len(self.steps) else f"Step {step_index + 1}"
        
        if status == 'active':
            if self.progress and self.task_id:
                self.progress.update(self.task_id, description=f"[yellow]{message or step_name}[/yellow]")
        elif status == 'completed':
            if self.progress and self.task_id:
                self.progress.update(self.task_id, advance=1)
                console.print(f"[green]✅ {message or f'{step_name} completed'}[/green]")
        elif status == 'failed':
            console.print(f"[red]❌ {message or f'{step_name} failed'}[/red]")
        elif status == 'skipped':
            console.print(f"[dim]⏭️  {message or f'{step_name} skipped'}[/dim]")
        else:
            console.print(f"[blue]ℹ️  {message or step_name}[/blue]")
    
    def display_results(self, result: Dict[str, Any], mode: str):
        """Display final results"""
        # Stop progress bar
        if self.progress:
            self.progress.stop()
        
        duration = time.time() - self.start_time
        
        console.print()
        console.print("=" * 60)
        
        if result.get('success', False):
            # Success display
            console.print(Panel.fit(
                "[bold green]🎊 WORKFLOW PROCESSING COMPLETED SUCCESSFULLY![/bold green]",
                border_style="green"
            ))
            
            # Create workflow details table
            table = Table(title="📋 Workflow Details", box=box.ROUNDED)
            table.add_column("Property", style="white bold")
            table.add_column("Value", style="cyan")
            
            table.add_row("Mode", mode.upper())
            table.add_row("Workflow ID", str(result.get('workflow_id', 'N/A')))
            table.add_row("Version", str(result.get('workflow_version', 'N/A')))
            table.add_row("Status", str(result.get('status', 'N/A')))
            table.add_row("Duration", f"{duration:.1f}s")
            
            console.print(table)
            
            # Display success message
            if result.get('message'):
                console.print()
                console.print(f"[green]💬 {result['message']}[/green]")
            
        else:
            # Failure display
            console.print(Panel.fit(
                "[bold red]❌ WORKFLOW PROCESSING FAILED[/bold red]",
                border_style="red"
            ))
            
            error_msg = result.get('error', 'Unknown error occurred')
            console.print()
            console.print(Panel(
                f"[red]{error_msg}[/red]",
                title="💥 Error Details",
                border_style="red"
            ))
        
        console.print()
        console.print("=" * 60)
        console.print(f"[dim]Total processing time: {duration:.1f} seconds[/dim]")
        console.print()
    
    @staticmethod
    def display_help():
        """Display help information"""
        console.print()
        console.print(Panel.fit(
            "[bold cyan]🔧 MCP Workflow NLP CLI - Help[/bold cyan]",
            border_style="cyan"
        ))
        console.print()
        
        console.print("[bold]DESCRIPTION:[/bold]")
        console.print("  Process natural language descriptions into complete workflows")
        console.print("  with authentication, AI processing, and API integration.")
        console.print()
        
        console.print("[bold]USAGE:[/bold]")
        console.print("  [yellow]python3 cli.py create <description>[/yellow]")
        console.print("  [yellow]python3 cli.py update <workflowId> <version> <description>[/yellow]")
        console.print("  [yellow]python3 cli.py --interactive[/yellow]")
        console.print("  [yellow]python3 cli.py --help[/yellow]")
        console.print()
        
        console.print("[bold]EXAMPLES:[/bold]")
        console.print("  [green]# Create new workflow[/green]")
        console.print('  [dim]python3 cli.py create "Create a workflow with 2 documents- Sanction and Loan. 2 invitees- Ronit and Salvi"[/dim]')
        console.print()
        console.print("  [green]# Update existing workflow[/green]")
        console.print('  [dim]python3 cli.py update 8e761977-9ac1-4f93-ba65-176a16b2816d 1.0 "Updated description"[/dim]')
        console.print()
        console.print("  [green]# Interactive mode[/green]")
        console.print("  [dim]python3 cli.py --interactive[/dim]")
        console.print()
        
        console.print("[bold]OPTIONS:[/bold]")
        console.print("  [yellow]-i, --interactive[/yellow]    Start interactive mode")
        console.print("  [yellow]-h, --help[/yellow]        Show this help message")
        console.print("  [yellow]-v, --verbose[/yellow]     Enable verbose output")
        console.print("  [yellow]--json[/yellow]            Output results as JSON")
        console.print()
        
        console.print("[bold]WORKFLOW PROCESS:[/bold]")
        steps = [
            '🔐 Authentication with hardcoded credentials',
            '🆕 Workflow creation/setup',
            '🤖 Natural language processing with Gemini AI',
            '📊 JSON parsing and data extraction',
            '🔧 Dynamic properties generation',
            '🆔 UUID generation for identifiers',
            '🔄 Workflow update via API',
            '🎉 Workflow approval and finalization'
        ]
        for i, step in enumerate(steps, 1):
            console.print(f"  [dim]{i}. {step}[/dim]")
        console.print()
    
    @staticmethod
    def display_error(message: str, details: Optional[str] = None):
        """Display error message"""
        console.print()
        console.print(Panel.fit(
            "[bold red]❌ ERROR[/bold red]",
            border_style="red"
        ))
        console.print()
        console.print(f"[red]   {message}[/red]")
        
        if details:
            console.print()
            console.print("[bold]Details:[/bold]")
            console.print(f"[dim]   {details}[/dim]")
        
        console.print()
        console.print("[yellow]💡 Use --help for usage information[/yellow]")
        console.print()
    
    @staticmethod
    def display_welcome():
        """Display welcome message"""
        console.print()
        console.print("=" * 60)
        console.print(Panel.fit(
            "[bold cyan]🔧 MCP Workflow NLP CLI[/bold cyan]\n[dim]Natural Language to Workflow Processing[/dim]",
            border_style="cyan"
        ))
        console.print("[dim]🔐 All credentials hardcoded - no setup required[/dim]")
        console.print("[dim]🤖 Powered by Gemini AI for natural language processing[/dim]")
        console.print("[dim]🚀 Complete workflow automation pipeline[/dim]")
        console.print("=" * 60)
        console.print()