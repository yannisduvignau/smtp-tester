"""
Terminal UI utilities for smtp-tester.

This module provides Rich-based console output, tables, prompts,
and other UI components for the SMTP tester application.
"""

import sys

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.prompt import Prompt, Confirm
    from rich.text import Text
    from rich.rule import Rule
    from rich import box
    from rich.padding import Padding
    from rich.align import Align
except ImportError:
    print("Error: 'rich' library is required.")
    print("Install it with: pip install rich")
    sys.exit(1)

from .providers import PRESETS

# Global console instance
console = Console()

# Status icons and colors
ICONS = {"ok": "✓", "fail": "✗", "warn": "⚠", "skip": "—"}
COLORS = {"ok": "green", "fail": "red", "warn": "yellow", "skip": "dim"}


def print_banner():
    """
    Print the application banner.

    Displays the SMTP TEST ASCII art banner with version information.
    """
    banner = """
 ███████╗███╗   ███╗████████╗██████╗     ████████╗███████╗███████╗████████╗
 ██╔════╝████╗ ████║╚══██╔══╝██╔══██╗    ╚══██╔══╝██╔════╝██╔════╝╚══██╔══╝
 ███████╗██╔████╔██║   ██║   ██████╔╝       ██║   █████╗  ███████╗   ██║   
 ╚════██║██║╚██╔╝██║   ██║   ██╔═══╝        ██║   ██╔══╝  ╚════██║   ██║   
 ███████║██║ ╚═╝ ██║   ██║   ██║            ██║   ███████╗███████║   ██║   
 ╚══════╝╚═╝     ╚═╝   ╚═╝   ╚═╝            ╚═╝   ╚══════╝╚══════╝   ╚═╝   """

    console.print(Text(banner, style="bold cyan"))
    console.print(
        Align.center(
            Text("Battle-test any SMTP server in seconds  •  v1.0.0", style="dim italic")
        )
    )
    console.print()


def show_presets_table():
    """
    Display a table of all available provider presets.

    Shows provider name, host, ports, and configuration notes in a formatted table.
    """
    table = Table(
        title="Available Provider Presets",
        box=box.ROUNDED,
        title_style="bold",
        header_style="bold cyan",
        border_style="bright_black",
        show_lines=True,
    )
    table.add_column("Key", style="bold yellow", width=12)
    table.add_column("Provider", width=20)
    table.add_column("Host", style="dim", width=32)
    table.add_column("TLS Port", justify="center", width=10)
    table.add_column("SSL Port", justify="center", width=10)
    table.add_column("Note", style="dim italic", width=46)

    for key, p in PRESETS.items():
        if key == "custom":
            continue
        table.add_row(
            key,
            f"{p['icon']}  {p['name']}",
            p["host"],
            str(p["port_tls"]) if p["port_tls"] else "—",
            str(p["port_ssl"]) if p["port_ssl"] else "—",
            p["note"][:45] + "…" if len(p["note"]) > 45 else p["note"],
        )

    console.print(Padding(table, (1, 0)))


def pick_preset() -> tuple:
    """
    Interactive preset selection.

    Displays available presets and prompts user to choose one.

    Returns:
        tuple: (preset_dict, preset_key) - Selected preset configuration and its key.

    Examples:
        >>> preset, key = pick_preset()
        >>> print(preset["name"])
        Gmail
    """
    show_presets_table()

    keys = list(PRESETS.keys())
    choice = Prompt.ask(
        "\n[bold cyan]Select a preset[/]  (or type [yellow]custom[/] for manual entry)",
        choices=keys,
        default="custom",
    )
    return PRESETS[choice], choice


def gather_credentials(preset: dict, preset_key: str) -> dict:
    """
    Interactively gather SMTP credentials from user.

    Prompts for connection details, authentication, and test email settings.

    Args:
        preset (dict): Provider preset configuration.
        preset_key (str): Key identifier for the preset.

    Returns:
        dict: Complete credential configuration including:
            - host: SMTP server hostname
            - port: SMTP port number
            - encryption: Encryption method (ssl, starttls, none)
            - username: SMTP username
            - password: SMTP password
            - from_addr: From email address
            - to_addr: To email address
            - subject: Email subject line
            - preset_name: Name of the provider

    Examples:
        >>> preset = get_provider("gmail")
        >>> creds = gather_credentials(preset, "gmail")
        >>> print(creds["host"])
        smtp.gmail.com
    """
    p = preset
    color = p["color"]

    console.print()
    console.print(
        Panel(
            f"[bold]{p['icon']}  {p['name']}[/]\n[dim]{p['note']}[/]"
            + (f"\n[dim][link={p['doc']}]{p['doc']}[/link][/dim]" if p["doc"] else ""),
            title=f"[bold {color}]Provider Config[/]",
            border_style=color,
            padding=(1, 2),
        )
    )

    console.print(Rule("[dim]Connection[/dim]", style="bright_black"))

    host = Prompt.ask("[cyan]SMTP Host[/]", default=p["host"] or "")
    while not host:
        console.print("[red]Host cannot be empty.[/]")
        host = Prompt.ask("[cyan]SMTP Host[/]")

    # Port selection
    default_port = str(p["port_tls"] or p["port_ssl"] or 587)
    port_str = Prompt.ask(
        f"[cyan]Port[/] [dim](common: 25, 465[SSL], 587[TLS], 2525)[/]",
        default=default_port,
    )
    try:
        port = int(port_str)
    except ValueError:
        console.print("[red]Invalid port, using 587.[/]")
        port = 587

    # Encryption
    if port == 465:
        default_enc = "ssl"
    else:
        default_enc = "starttls"

    encryption = Prompt.ask(
        "[cyan]Encryption[/]",
        choices=["ssl", "starttls", "none"],
        default=default_enc,
    )

    console.print(Rule("[dim]Authentication[/dim]", style="bright_black"))

    username = Prompt.ask("[cyan]Username[/]")
    password = Prompt.ask("[cyan]Password[/]", password=True)

    console.print(Rule("[dim]Test Email[/dim]", style="bright_black"))

    from_addr = Prompt.ask("[cyan]From address[/]", default=username)
    to_addr = Prompt.ask("[cyan]To address[/]  [dim](where the test email is sent)[/dim]")

    subject = Prompt.ask(
        "[cyan]Subject[/]",
        default="[SMTP Test] Connection verified ✓",
    )

    return {
        "host": host,
        "port": port,
        "encryption": encryption,
        "username": username,
        "password": password,
        "from_addr": from_addr,
        "to_addr": to_addr,
        "subject": subject,
        "preset_name": p["name"],
    }


def display_results(result, creds: dict):
    """
    Display SMTP test results in a formatted manner.

    Shows step-by-step test results with color-coded status indicators
    and a summary panel.

    Args:
        result (SMTPTestResult): Test result object containing steps and status.
        creds (dict): Credential configuration used for testing.

    Examples:
        >>> display_results(test_result, credentials)
    """
    console.print()
    console.print(Rule("[bold]Test Results[/]", style="bright_black"))
    console.print()

    for label, status, detail in result.steps:
        icon = ICONS.get(status, "?")
        color = COLORS.get(status, "white")
        icon_text = Text(f"  {icon} ", style=f"bold {color}")
        label_text = Text(f"{label:<20}", style="bold")
        detail_text = Text(detail, style="dim")
        line = Text.assemble(icon_text, label_text, detail_text)
        console.print(line)

    console.print()

    if result.success:
        summary = Panel(
            Text.assemble(
                Text("  ✓ ALL CHECKS PASSED\n\n", style="bold green"),
                Text(f"  Test email delivered to ", style="white"),
                Text(f"{creds['to_addr']}\n", style="bold cyan"),
                Text(f"  Round-trip latency: ", style="white"),
                Text(f"{result.latency_ms} ms\n", style="bold yellow"),
                Text(f"\n  Server   : {creds['host']}:{creds['port']}\n", style="dim"),
                Text(f"  Encryption: {creds['encryption'].upper()}\n", style="dim"),
                Text(f"  Auth user : {creds['username']}\n", style="dim"),
            ),
            title="[bold green]Success[/]",
            border_style="green",
            padding=(1, 2),
        )
    else:
        summary = Panel(
            Text.assemble(
                Text("  ✗ TEST FAILED\n\n", style="bold red"),
                Text(f"  {result.error or 'Unknown error'}\n", style="red"),
                Text("\n  Tip: Check the step that failed above for details.", style="dim"),
            ),
            title="[bold red]Failed[/]",
            border_style="red",
            padding=(1, 2),
        )

    console.print(summary)
    console.print()


def show_config_summary(creds: dict) -> bool:
    """
    Display configuration summary and ask for confirmation.

    Args:
        creds (dict): Credential configuration to display.

    Returns:
        bool: True if user confirms to proceed, False otherwise.

    Examples:
        >>> should_proceed = show_config_summary(credentials)
    """
    console.print()
    summary_table = Table(box=box.MINIMAL, show_header=False, padding=(0, 2))
    summary_table.add_column("Key", style="dim", width=16)
    summary_table.add_column("Value", style="bold")
    summary_table.add_row("Host", f"{creds['host']}:{creds['port']}")
    summary_table.add_row("Encryption", creds["encryption"].upper())
    summary_table.add_row("Username", creds["username"])
    summary_table.add_row("Password", "•" * min(len(creds["password"]), 16))
    summary_table.add_row("From", creds["from_addr"])
    summary_table.add_row("To", creds["to_addr"])

    console.print(
        Panel(
            summary_table,
            title="[bold]Review Configuration[/]",
            border_style="bright_black",
            padding=(1, 1),
        )
    )

    return Confirm.ask("\n[bold]Run test?[/]", default=True)
