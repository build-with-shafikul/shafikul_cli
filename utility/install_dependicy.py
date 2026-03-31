import sys
import subprocess
from rich.console import Console




console = Console()
# =========================================================
# 🌐 package install for dependicy
# =========================================================
def install_dependencies(packages: list[str]):
    console.print("[cyan]🌐 Installing dependencies...[/]")
    for pkg in packages:
        subprocess.call([sys.executable, "-m", "pip", "install", pkg])
