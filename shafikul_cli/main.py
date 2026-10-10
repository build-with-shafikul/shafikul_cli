import os, subprocess
import typer, re
from pathlib import Path
from typing import Optional
import questionary
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from importlib.metadata import version as project_version
from shafikul_cli.utility.install_dependicy import install_dependencies, alembic_init, user_table_autogenerate, select_db_user
from shafikul_cli.utility.ensure_db import ensure_db_in_main
from shafikul_cli.utility.ensure_main import ensure_main_py
from shafikul_cli.utility.env_generate import ensure_env_file
from shafikul_cli.utility.create_html_file import create_html_file
from shafikul_cli.utility.create_file_structure import create_file_structure
from shafikul_cli.utility.create_file_content import file_inside_content
from shafikul_cli.utility.helper_function import edit_migration_env


app = typer.Typer(help="Shafikul CLI for FastAPI")
create_app_cli = typer.Typer(help="Create FastAPI components")
app.add_typer(create_app_cli, name="create", help="Create FastAPI project or model structure")
console = Console()

# =========================================================
# 🎨 COLORED BANNER
# =========================================================
def show_banner():
    banner = Text("Shafikul CLI", style="bold cyan")
    subtitle = Text(f"Version v{project_version('shafikul-cli')} • FastAPI Toolkit", style="green")

    panel = Panel.fit(
        Text.assemble(banner, "\n", subtitle),
        border_style="bright_blue",
    )

    console.print(panel)

# =========================================================
# Select Folder DIR
# =========================================================
def select_project_directory() -> Path:
    current_dir = Path.cwd()

    choice = questionary.select(
        "Where do you want to create the project?",
        choices=[
            "New folder",
            "Current directory",
            "Default (demo_folder)",
        ],
        default="Default (demo_folder)",
    ).ask()

    if choice is None:
        raise typer.Abort()

    if choice == "Current directory":
        return current_dir

    if choice == "Default (demo_folder)":
        project_dir = current_dir / "demo_folder"

    else:
        folder_name = questionary.text(
            "Enter your project folder name:"
        ).ask()

        if not folder_name or not folder_name.strip():
            raise typer.Abort()

        folder_name = folder_name.strip()

        if (
            folder_name in {".", ".."}
            or Path(folder_name).is_absolute()
            or len(Path(folder_name).parts) != 1
        ):
            typer.echo("Invalid folder name.")
            raise typer.Exit(code=1)

        project_dir = current_dir / folder_name

    if project_dir.exists() and (
        not project_dir.is_dir() or any(project_dir.iterdir())
    ):
        typer.echo(f"Folder already exists and is not empty: {project_dir}")
        raise typer.Exit(code=1)

    project_dir.mkdir(parents=True, exist_ok=True)

    return project_dir

# =========================================================
# 📘 ABOUT & (--version) COMMAND
# =========================================================
@app.callback(invoke_without_command=True)
def show_option_command(
    ctx: typer.Context,
    version: bool = typer.Option(
        False, "--version", "-V", "-v",
        help="Show CLI version",
        is_eager=True,
    ),
    about: bool = typer.Option(
        False, "--about", "-A", "-a",
        help="Show information about Shafikul CLI",
        is_eager=True,
    ),
):
    if version:
        console.print(f"[bold green]Shafikul CLI v{project_version("shafikul-cli")}[/]")
        raise typer.Exit()
    
    if about:
        show_banner()
        console.print("\n[bold]Author:[/] MD: Shafikul Islam")
        console.print("[bold]Purpose:[/] FastAPI project scaffolding")
        console.print("[bold]GitHub:[/] https://github.com/build-with-shafikul/shafikul_cli")
        console.print("[bold]License:[/] MIT License\n")
        raise typer.Exit()
    
    # 👉 যদি কোনো command না দেয়
    if ctx.invoked_subcommand is None:
        typer.echo(ctx.get_help())
        raise typer.Exit()
    
# =========================================================
# 🛠 CREATE APP
# =========================================================
@create_app_cli.command("app")
def create_app():
    """Create FastAPI project structure"""
    # target: Optional[str] = typer.Argument(None, help="structure")
    
    show_banner()
    project_dir = select_project_directory()
    # All relative paths will now point inside the selected folder
    os.chdir(project_dir)
    console.print(f"[bold cyan]Project location:[/] {project_dir.resolve()}")
   
    folders = [
        "app",
        "app/models",
        "app/database",
        "config",
        "asset/css",
        "asset/images",
        "asset/js",
        "static/images",
        "router/web",
        "router/api",
        "templates/layouts",
        "templates/pages/auth",
        "templates/pages/authenticated",
        "templates/pages/error",
        "templates/pages/public",
        "utility"
    ]

    files = [
        ".env",
        ".env.example",
        ".gitignore",
        "requirements.txt",
        "README.md",
        "main.py",
        "config/app.py",
        "app/database/database.py",
        "app/models/__init__.py",
        "app/models/users.py",
        "asset/css/style.css",
        "static/images/icon.png",
        "static/images/favicon.ico",
        "asset/js/script.js",
        
        # Router File
        "router/api/__init__.py",
        "router/api/users.py",
        "router/web/__init__.py",
        "router/web/auth.py",
        "router/web/error.py",
        "router/web/public.py",

        # 
        "utility/helper_function.py",
        "templates/layouts/main.html",
        "templates/layouts/auth.html",
        "templates/pages/public/index.html",
        "templates/pages/error/notfound.html",
        "templates/pages/authenticated/dashboard.html",
        "templates/pages/auth/login.html",
        "templates/pages/auth/registater.html",
    ]

    for folder in folders:
        console.print("[bold green]Creating Folder: [/] " + folder )
        os.makedirs(folder, exist_ok=True)

    for file in files:
        file_inside_content(file, project_version('shafikul-cli'))

    console.print("\n[green]Project structure created successfully![/]")

    # ==========================================
    # Install Dependices
    # ==========================================
    # install_dependencies([
    #     "python-dotenv",
    #     "fastapi",
    #     "uvicorn[standard]",
    #     "jinja2",
    #     "sqlalchemy",
    #     "itsdangerous",
    #     "passlib[bcrypt]",
    #     "argon2-cffi",
    #     "python-multipart",
    #     "alembic",
    #     "pymysql"
    # ])

    # ==========================================
    # user select database `mysql` or `sqlite`
    # ==========================================
    user_select_db = select_db_user(".env")

    # ==========================================
    # sqlalchemy alembic initionalize
    # ==========================================
    alembic_init()

    # ==========================================
    # sqlalchemy Migration Env add .env file database url
    # ==========================================
    edit_migration_env()

    # ==========================================
    # User Select Database (mysql/sqlite) and Create User Table
    # ==========================================
    if user_select_db == "mysql":
        console.print(
            Panel(
                "[bold yellow]Please make sure to configure your MySQL database settings in the .env file before proceeding with the migration.[/]",
                title="Warning: Configure MySQL Database",
                border_style="yellow"
            )
        )
        console.print(
            Panel(
                "[bold green]Configuration Success. Then run `python main.py`.[/]",
                title="Next Steps",
                border_style="blue"
            )
        )
        return
    
    # ==========================================
    # User Table Create
    # ==========================================
    user_table_autogenerate()

    # 🔥 prompt user
    answer = input("🚀 Do you want to start server? (y/n): ").strip().lower()

    if answer == "y":
        console.print(
            Panel(
                "[bold underline cyan]uvicorn main:app --reload[/]",
                title="🌐 Running Server",
                border_style="green"
            )
        )

        subprocess.run([
            "uvicorn",
            "main:app",
            "--reload"
        ])

# =========================================================
# 🛠 CREATE Model
# =========================================================
@create_app_cli.command("model")
def create_model(model_name: str):
    """Create FastAPI model"""
    show_banner()

    # model path
    model_path = Path("app/models")
    if not model_path.exists():
        console.print(f"[red]Model directory does not exist. Please create the project first.[/]")
        raise typer.Exit(code=1)
    
    class_name = "".join(word.capitalize() for word in re.split(r"[_\-\s]+", model_name) if word)

    # Create the model file
    model_file_path = Path("app/models") / f"{model_name}.py"
    if model_file_path.exists():
        console.print(f"[red]Model '{model_name}' already exists.[/]")
        raise typer.Exit(code=1)

    with open(model_file_path, "w") as model_file:
        model_file.write(f"from sqlalchemy import Column, Integer, String, DateTime\n")
        model_file.write(f"from app.database.database import Base\n\n")
        model_file.write(f"from datetime import datetime\n\n")
        model_file.write(f"class {class_name}(Base):\n")
        model_file.write(f"    __tablename__ = '{model_name.lower()}'\n")
        model_file.write(f"    id = Column(Integer, primary_key=True, index=True)\n")
        model_file.write(f"    # Add More Column....\n")
        model_file.write(f"    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)\n")
        model_file.write(f"    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)\n")

    # Update app/models/init.py if it exists
    init_file_path = Path("app/models/__init__.py")
    if init_file_path.exists():
        import_statement = (f"from app.models.{model_name} import {class_name}\n")

        with open(init_file_path, "r", encoding="utf-8") as init_file:
            existing_content = init_file.read()

        if import_statement not in existing_content:
            with open(init_file_path, "a", encoding="utf-8") as init_file:
                init_file.write(f"\n{import_statement}\n")

    console.print(f"[green]Model '{model_name}' created successfully![/]")


if __name__ == "__main__":
    app()