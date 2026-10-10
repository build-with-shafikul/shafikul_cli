import sys, re
from rich.panel import Panel
import subprocess
from rich.console import Console
from pathlib import Path
import questionary
import typer


console = Console()

# =========================================================
# 🌐 package install for dependicy
# =========================================================
def install_dependencies(packages: list[str]):
    console.print(
        Panel(
            "[bold green]🌐 Installing...[/]",
            title="Install Dependencies",
            border_style="green"
        )
    )
    for pkg in packages:
        try:
            subprocess.call([sys.executable, "-m", "pip", "install", pkg])

        except subprocess.CalledProcessError as e:
            console.print(f"[red]Failed to initialize {pkg}: {e}[/]")

# =========================================================
# sqlalchemy init command run
# =========================================================
def alembic_init():
    console.print(
        Panel(
            "[bold underline cyan]Migrations Initialize[/]",
            title="🚀 Initialize",
            border_style="green"
        )
    )

    try:
        subprocess.run(
            [sys.executable,  "-m", "alembic", "init", "migrations"], 
            check=True
        )
        console.print("[green]Initialized successfully[/]")
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Failed to initialize Alembic: {e}[/]")


# =========================================================
# Create User Table
# =========================================================
def user_table_autogenerate():
    console.print(
        Panel(
            "[bold underline cyan]Create default users table[/]",
            title="Creating User Table ...",
            border_style="green"
        )
    )

    try:
        subprocess.run(
            [ sys.executable, "-m", "alembic", "revision", "--autogenerate", "-m", "create users table"],
            check=True
        )

        console.print(
            Panel(
                "[bold underline cyan]Database Migration Successful.[/]",
                title="Migrate In DB ...",
                border_style="green"
            )
        )

        subprocess.run(
            [sys.executable, "-m", "alembic", "upgrade", "head"],
            check=True
        )

        console.print("[green]User Table Create successfully[/]")
        console.print(
            Panel(
                "[bold cyan]User Table Creation in DB successfully.[/]",
                title="User Table In DB...",
                border_style="green"
            )
        )
    except subprocess.CalledProcessError as e:
        console.print(f"[red]Failed to Create User Table: {e}[/]")

# =========================================================
# User select database `mysql` or `sqlite`
# =========================================================
def select_db_user(file_nm):
    choice = questionary.select(
        "Select Database (mysql/sqlite):",
        choices=[ "mysql", "Default (sqlite)"],
        default="Default (sqlite)",
    ).ask()

    if choice is None:
        raise typer.Abort()

    connector_type = "mysql" if choice == "mysql" else "sqlite"

    with open(file_nm, "r", encoding="utf-8") as f:
            data = f.read()
    data = re.sub(r'(?m)^CONNECTOR_TYPE=.*$', f'CONNECTOR_TYPE="{connector_type}"', data)

    with open(file_nm, "w", encoding="utf-8") as f:
            f.write(data)

    return connector_type