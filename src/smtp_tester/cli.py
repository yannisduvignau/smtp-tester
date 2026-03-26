#!/usr/bin/env python3
"""
Command-line interface for smtp-tester.

This module provides the main CLI entry point with argument parsing
and orchestration of the SMTP testing workflow.
"""

import argparse
import sys

from rich.progress import (
    Progress,
    SpinnerColumn,
    TextColumn,
    BarColumn,
    TimeElapsedColumn,
)
from rich.table import Table
from rich import box

from .providers import PRESETS, get_provider
from .ui import (
    console,
    print_banner,
    show_presets_table,
    pick_preset,
    gather_credentials,
    display_results,
    show_config_summary,
)
from .client import run_smtp_test
from .formatter import format_result_json, format_batch_summary_json
from .batch import run_batch_tests


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure argument parser.

    Returns:
        argparse.ArgumentParser: Configured argument parser.

    Examples:
        >>> parser = create_parser()
        >>> args = parser.parse_args(['--preset', 'gmail'])
        >>> print(args.preset)
        gmail
    """
    parser = argparse.ArgumentParser(
        description="smtp-tester — Battle-test SMTP credentials from the terminal",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Presets:
  gmail, outlook, office365, yahoo, sendgrid, mailgun, ses, postmark, mailjet, zoho, icloud, custom

Examples:
  smtp-tester                         # Interactive mode, choose preset
  smtp-tester --preset gmail          # Start with Gmail pre-filled
  smtp-tester --list-presets          # Show all available presets

Documentation:
  https://github.com/yannisduvignau/smtp-tester
        """,
    )
    parser.add_argument(
        "--version",
        action="version",
        version="smtp-tester 1.0.0",
        help="Show program version and exit",
    )
    parser.add_argument(
        "--preset",
        choices=list(PRESETS.keys()),
        help="Pre-select a provider preset",
    )
    parser.add_argument(
        "--list-presets",
        action="store_true",
        help="List all available provider presets and exit",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results in JSON format (for automation)",
    )
    parser.add_argument(
        "--batch",
        metavar="FILE",
        help="Run batch tests from configuration file (YAML or JSON)",
    )
    parser.add_argument(
        "--fail-fast",
        action="store_true",
        help="Stop batch testing on first failure",
    )
    return parser


def main():
    """
    Main entry point for the CLI application.

    Handles command-line arguments, user interaction, and test execution.
    Supports both interactive mode and command-line preset selection.

    Examples:
        Run in interactive mode:
        >>> main()

        Run with preset:
        >>> sys.argv = ['smtp-tester', '--preset', 'gmail']
        >>> main()
    """
    parser = create_parser()
    args = parser.parse_args()

    # Handle batch mode
    if args.batch:
        return handle_batch_mode(args)

    # Normal mode
    if not args.json:
        print_banner()

    if args.list_presets:
        show_presets_table()
        sys.exit(0)

    try:
        # Select preset
        if args.preset:
            preset = PRESETS[args.preset]
            preset_key = args.preset
            if not args.json:
                console.print(
                    f"[bold]{preset['icon']}  Using preset: {preset['name']}[/]",
                )
        else:
            preset, preset_key = pick_preset()

        # Gather credentials
        creds = gather_credentials(preset, preset_key)

        # Show configuration summary and confirm
        if not args.json and not show_config_summary(creds):
            console.print("[dim]Aborted.[/dim]")
            sys.exit(0)

        # Run test with progress indicator
        if not args.json:
            console.print()
            with Progress(
                SpinnerColumn(style="cyan"),
                TextColumn("[bold cyan]{task.description}"),
                BarColumn(
                    style="bright_black", complete_style="cyan", finished_style="green"
                ),
                TimeElapsedColumn(),
                console=console,
                transient=True,
            ) as progress:
                task = progress.add_task("Connecting to SMTP server…", total=None)
                result = run_smtp_test(creds)
                progress.update(task, description="Done.", completed=True, total=1)
        else:
            result = run_smtp_test(creds)

        # Display results
        if args.json:
            print(format_result_json(result, creds))
        else:
            display_results(result, creds)

            # Offer to run another test
            from rich.prompt import Confirm

            if Confirm.ask("[dim]Run another test?[/]", default=False):
                console.print("\n")
                main()

    except KeyboardInterrupt:
        if not args.json:
            console.print("\n\n[dim]Interrupted. Goodbye.[/dim]")
        sys.exit(0)
    except Exception as e:
        if args.json:
            import json

            print(json.dumps({"success": False, "error": str(e)}))
        else:
            console.print(f"\n[bold red]Error:[/] {e}")
        sys.exit(1)


def handle_batch_mode(args):
    """
    Handle batch testing mode.

    Args:
        args: Parsed command-line arguments.
    """
    if not args.json:
        print_banner()
        console.print(f"\n[bold cyan]Batch Testing Mode[/]\n", style="bold")
        console.print(f"Configuration: {args.batch}")
        console.print()

    try:
        # Run batch tests
        if not args.json:
            with Progress(
                SpinnerColumn(style="cyan"),
                TextColumn("[bold cyan]{task.description}"),
                TimeElapsedColumn(),
                console=console,
            ) as progress:
                task = progress.add_task("Running batch tests…", total=None)
                results = run_batch_tests(args.batch, fail_fast=args.fail_fast)
                progress.update(task, description="Batch complete.", completed=True)
        else:
            results = run_batch_tests(args.batch, fail_fast=args.fail_fast)

        # Display results
        if args.json:
            print(format_batch_summary_json(results))
        else:
            display_batch_results(results)

    except FileNotFoundError as e:
        if args.json:
            import json

            print(json.dumps({"success": False, "error": str(e)}))
        else:
            console.print(f"\n[bold red]Error:[/] {e}")
        sys.exit(1)
    except Exception as e:
        if args.json:
            import json

            print(json.dumps({"success": False, "error": str(e)}))
        else:
            console.print(f"\n[bold red]Error:[/] {e}")
        sys.exit(1)


def display_batch_results(results):
    """
    Display batch test results in a formatted table.

    Args:
        results: List of (config_name, result, creds) tuples.
    """
    console.print()

    # Summary table
    table = Table(
        title="Batch Test Results",
        box=box.ROUNDED,
        title_style="bold",
        header_style="bold cyan",
        show_lines=True,
    )

    table.add_column("Name", style="bold", width=20)
    table.add_column("Provider", width=15)
    table.add_column("Host", style="dim", width=25)
    table.add_column("Status", justify="center", width=10)
    table.add_column("Latency", justify="right", width=10)

    passed = 0
    failed = 0

    for config_name, result, creds in results:
        if result.success:
            status = "[green]✓ PASS[/]"
            passed += 1
        else:
            status = "[red]✗ FAIL[/]"
            failed += 1

        latency = f"{result.latency_ms} ms" if result.latency_ms else "—"

        table.add_row(
            config_name,
            creds.get("preset_name", "Unknown"),
            f"{creds.get('host', 'unknown')}:{creds.get('port', '?')}",
            status,
            latency,
        )

    console.print(table)
    console.print()

    # Summary
    total = len(results)
    pass_rate = (passed / total * 100) if total > 0 else 0

    summary_style = "green" if failed == 0 else "yellow" if passed > 0 else "red"
    console.print(
        f"[bold {summary_style}]Summary:[/] {passed}/{total} passed ({pass_rate:.1f}%), {failed} failed\n"
    )


if __name__ == "__main__":
    main()
