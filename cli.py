#!/usr/bin/env python3
"""
MCP Workflow NLP CLI
Command-line interface for natural language workflow processing
Integrates with existing MCP server without changing any implementation
"""

import asyncio
import json
import sys
import os
from typing import Optional, Dict, Any

# Add current directory to Python path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import click
from lib.cli_progress import CLIProgress

# Import existing MCP server (no changes to existing implementation)
from mcp_server import mcp

# Global variable to cache bearer token for the session
_cached_bearer_token = None

# CLI Configuration
@click.group(invoke_without_command=True)
@click.option('-i', '--interactive', is_flag=True, help='Start interactive mode')
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose output')
@click.option('--json', 'json_output', is_flag=True, help='Output results as JSON')
@click.option('--token', 'bearer_token', help='Bearer token for authentication')
@click.option('--version', is_flag=True, help='Show version information')
@click.pass_context
def cli(ctx, interactive, verbose, json_output, bearer_token, version):
    """MCP Workflow NLP CLI - Natural language workflow processing"""
    
    # Ensure context object exists
    ctx.ensure_object(dict)
    ctx.obj['verbose'] = verbose
    ctx.obj['json'] = json_output
    
    # Cache bearer token globally if provided
    global _cached_bearer_token
    if bearer_token:
        _cached_bearer_token = bearer_token
    
    if version:
        click.echo(click.style('MCP Workflow NLP CLI v1.0.0', fg='cyan', bold=True))
        click.echo(click.style('Natural Language to Workflow Processing', fg='gray'))
        return
    
    if interactive:
        asyncio.run(start_interactive_mode(verbose, json_output))
        return
    
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())

@cli.command()
@click.argument('description', required=False)
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose output')
@click.option('--json', 'json_output', is_flag=True, help='Output results as JSON')
@click.option('--token', 'bearer_token', help='Bearer token for authentication')
@click.pass_context
def create(ctx, description, verbose, json_output, bearer_token):
    """Create a new workflow from natural language description"""
    
    # Get description if not provided
    if not description:
        description = click.prompt('Enter workflow description', type=str)
    
    # Use context options if command options not provided
    verbose = verbose or ctx.obj.get('verbose', False)
    json_output = json_output or ctx.obj.get('json', False)
    
    # Get bearer token (from option, cache, or prompt)
    token = get_bearer_token(bearer_token)
    
    # Execute workflow creation
    asyncio.run(execute_workflow('create', {
        'user_requirement': description,
        'verbose': verbose,
        'json': json_output,
        'bearer_token': token
    }))

@cli.command()
@click.argument('workflow_id')
@click.argument('version')
@click.argument('description', required=False)
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose output')
@click.option('--json', 'json_output', is_flag=True, help='Output results as JSON')
@click.option('--token', 'bearer_token', help='Bearer token for authentication')
@click.pass_context
def update(ctx, workflow_id, version, description, verbose, json_output, bearer_token):
    """Update an existing workflow with new natural language description"""
    
    if not workflow_id or not version:
        click.echo(click.style('Error: Workflow ID and version are required', fg='red'), err=True)
        sys.exit(1)
    
    # Get description if not provided
    if not description:
        description = click.prompt('Enter updated workflow description', type=str)
    
    # Use context options if command options not provided
    verbose = verbose or ctx.obj.get('verbose', False)
    json_output = json_output or ctx.obj.get('json', False)
    
    # Get bearer token (from option, cache, or prompt)
    token = get_bearer_token(bearer_token)
    
    # Execute workflow update
    asyncio.run(execute_workflow('update', {
        'user_requirement': description,
        'workflow_id': workflow_id,
        'workflow_version': version,
        'verbose': verbose,
        'json': json_output,
        'bearer_token': token
    }))

def get_bearer_token(provided_token: Optional[str] = None) -> str:
    """Get bearer token from various sources with prompting"""
    global _cached_bearer_token
    
    # If token is provided as parameter, cache and use it
    if provided_token:
        _cached_bearer_token = provided_token
        return provided_token
    
    # If we have a cached token, use it
    if _cached_bearer_token:
        return _cached_bearer_token
    
    # Otherwise, prompt for token
    click.echo(click.style('\n🔐 Bearer token required for authentication', fg='yellow'))
    token = click.prompt('Enter bearer token', type=str, hide_input=True)
    
    # Cache the token for this session
    _cached_bearer_token = token
    return token

async def start_interactive_mode(verbose: bool = False, json_output: bool = False):
    """Start interactive CLI mode"""
    try:
        CLIProgress.display_welcome()
        
        click.echo(click.style('🎯 Interactive Mode - Follow the prompts to process workflows\n', fg='yellow'))

        while True:
            # Main menu
            click.echo(click.style('What would you like to do?', fg='white', bold=True))
            click.echo('1. 🆕 Create new workflow')
            click.echo('2. 🔄 Update existing workflow')
            click.echo('3. 🔧 Show configuration')
            click.echo('4. ❓ Help')
            click.echo('5. 🚪 Exit')
            
            choice = click.prompt('\nSelect option', type=click.IntRange(1, 5))

            if choice == 1:
                await interactive_create(verbose, json_output)
            elif choice == 2:
                await interactive_update(verbose, json_output)
            elif choice == 3:
                display_configuration()
            elif choice == 4:
                CLIProgress.display_help()
            elif choice == 5:
                click.echo(click.style('\n👋 Goodbye!\n', fg='cyan'))
                break

            # Ask if user wants to continue
            if choice != 5:
                if not click.confirm('\nWould you like to perform another operation?', default=True):
                    click.echo(click.style('\n👋 Goodbye!\n', fg='cyan'))
                    break

    except KeyboardInterrupt:
        click.echo(click.style('\n\n👋 Goodbye!\n', fg='cyan'))
    except Exception as e:
        CLIProgress.display_error('Interactive mode failed', str(e))
        sys.exit(1)

async def interactive_create(verbose: bool, json_output: bool):
    """Interactive create workflow"""
    description = click.prompt('Enter natural language workflow description', type=str)
    verbose_choice = click.confirm('Enable verbose output?', default=verbose)
    
    # Get bearer token
    token = get_bearer_token()
    
    await execute_workflow('create', {
        'user_requirement': description,
        'verbose': verbose_choice,
        'json': json_output,
        'bearer_token': token
    })

async def interactive_update(verbose: bool, json_output: bool):
    """Interactive update workflow"""
    workflow_id = click.prompt('Enter workflow ID', type=str)
    version = click.prompt('Enter workflow version', type=str)
    description = click.prompt('Enter updated workflow description', type=str)
    verbose_choice = click.confirm('Enable verbose output?', default=verbose)
    
    # Get bearer token
    token = get_bearer_token()
    
    await execute_workflow('update', {
        'user_requirement': description,
        'workflow_id': workflow_id,
        'workflow_version': version,
        'verbose': verbose_choice,
        'json': json_output,
        'bearer_token': token
    })

async def execute_workflow(mode: str, options: Dict[str, Any]):
    """Execute workflow with CLI progress tracking"""
    progress = CLIProgress()
    
    try:
        if not options['json']:
            progress.start()
        
        # Execute using existing MCP server implementation (no changes to existing code)
        if mode == 'create':
            result = await mcp.call_tool('create_workflow', 
                user_requirement=options['user_requirement'],
                bearer_token=options.get('bearer_token', '')
            )
        elif mode == 'update':
            result = await mcp.call_tool('update_workflow',
                user_requirement=options['user_requirement'],
                workflow_id=options['workflow_id'],
                workflow_version=options.get('workflow_version', '0.1'),
                bearer_token=options.get('bearer_token', '')
            )
        else:
            raise ValueError(f"Unknown workflow mode: {mode}")
        
        # Display results
        if options['json']:
            click.echo(json.dumps(result, indent=2))
        else:
            progress.display_results(result, mode)
        
        # Exit with appropriate code
        sys.exit(0 if result.get('success', False) else 1)

    except Exception as e:
        if options['json']:
            error_result = {
                'success': False,
                'error': str(e),
                'timestamp': asyncio.get_event_loop().time()
            }
            click.echo(json.dumps(error_result, indent=2))
        else:
            progress.display_results({
                'success': False,
                'error': str(e),
                'workflow_mode': mode
            }, mode)
        
        if options.get('verbose'):
            import traceback
            click.echo(click.style(f'\nVerbose Error Details:\n{traceback.format_exc()}', fg='red'), err=True)
        
        sys.exit(1)

def display_configuration():
    """Display current configuration"""
    from config import CONFIG
    
    click.echo(click.style('\n🔧 Current Configuration\n', fg='cyan', bold=True))
    
    click.echo(click.style('Authentication:', fg='white', bold=True))
    click.echo(click.style(f'  Base URL: {CONFIG.AUTH["BASE_URL"]}', fg='gray'))
    click.echo(click.style(f'  Username: {CONFIG.AUTH["USERNAME"]}', fg='gray'))
    click.echo(click.style(f'  Password: {"*" * len(CONFIG.AUTH["PASSWORD"])}', fg='gray'))
    
    click.echo(click.style('\nWorkflow Template:', fg='white', bold=True))
    click.echo(click.style(f'  Template ID: {CONFIG.WORKFLOW_TEMPLATE["ID"]}', fg='gray'))
    click.echo(click.style(f'  Template Version: {CONFIG.WORKFLOW_TEMPLATE["VERSION"]}', fg='gray'))
    
    click.echo(click.style('\nGemini AI:', fg='white', bold=True))
    click.echo(click.style(f'  Base URL: {CONFIG.GEMINI["BASE_URL"]}', fg='gray'))
    click.echo(click.style(f'  Model: {CONFIG.GEMINI["MODEL"]}', fg='gray'))
    click.echo(click.style(f'  API Key: {CONFIG.GEMINI["API_KEY"][:8]}...', fg='gray'))
    
    click.echo(click.style('\nEndpoints:', fg='white', bold=True))
    for key, value in CONFIG.ENDPOINTS.items():
        click.echo(click.style(f'  {key}: {value}', fg='gray'))
    
    click.echo()

def main():
    """Main CLI entry point"""
    try:
        cli()
    except KeyboardInterrupt:
        click.echo(click.style('\n\n👋 Operation cancelled\n', fg='yellow'))
        sys.exit(1)
    except Exception as e:
        CLIProgress.display_error('CLI execution failed', str(e))
        sys.exit(1)

if __name__ == '__main__':
    main()