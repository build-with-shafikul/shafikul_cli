from setuptools import setup

VERSION = "0.1.0"

setup(
    name="shafikul-cli",
    version=VERSION,
    py_modules=["shafikul_cli"], 
    install_requires=[
        "typer", "rich",
    ],
    entry_points={
        "console_scripts": [
            "shafikul=shafikul_cli:app",
        ],
    },
)