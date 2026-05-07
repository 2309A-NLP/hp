import argparse
import subprocess
import sys
import webbrowser
from pathlib import Path


VALID_COMMANDS = [
    "fast",
    "milvus",
    "integration",
    "all",
    "server",
    "docs",
    "where",
]


def get_project_root() -> Path:
    """
    Current file:
        dev.py

    Project root:
        rag-roleplay-system
    """
    return Path(__file__).resolve().parent


def check_project_root(project_root: Path) -> None:
    """
    Make sure this file is really inside the project root.
    """

    required_paths = [
        project_root / "app",
        project_root / "tests",
        project_root / "scripts",
        project_root / "pytest.ini",
    ]

    missing = [path for path in required_paths if not path.exists()]

    if missing:
        print()
        print("=" * 60)
        print("ERROR: This does not look like the project root.")
        print(f"Current path: {project_root}")
        print()
        print("Missing:")
        for path in missing:
            print(f"- {path}")
        print("=" * 60)
        sys.exit(1)


def run_command(command: list[str], project_root: Path) -> None:
    """
    Run a command from the project root.
    """

    print()
    print("=" * 60)
    print("Running command:")
    print(" ".join(command))
    print(f"Working directory: {project_root}")
    print("=" * 60)
    print()

    result = subprocess.run(
        command,
        cwd=project_root,
    )

    if result.returncode != 0:
        print()
        print("=" * 60)
        print("FAILED")
        print(f"Exit code: {result.returncode}")
        print("=" * 60)
        sys.exit(result.returncode)

    print()
    print("=" * 60)
    print("PASSED")
    print("=" * 60)


def run_test_mode(mode: str, project_root: Path) -> None:
    """
    Delegate test running to scripts/test_all.py.
    """

    command = [
        sys.executable,
        "scripts/test_all.py",
        mode,
    ]

    run_command(command, project_root)


def run_server(project_root: Path) -> None:
    """
    Start local FastAPI development server.
    """

    command = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--reload",
    ]

    print()
    print("=" * 60)
    print("Starting development server...")
    print("Swagger docs: http://127.0.0.1:8000/docs")
    print("Press CTRL+C to stop the server.")
    print("=" * 60)

    subprocess.run(
        command,
        cwd=project_root,
    )


def open_docs() -> None:
    """
    Open Swagger docs in browser.
    """

    url = "http://127.0.0.1:8000/docs"

    print()
    print("=" * 60)
    print(f"Opening Swagger docs: {url}")
    print("Make sure the server is already running.")
    print("=" * 60)

    webbrowser.open(url)


def show_where(project_root: Path) -> None:
    """
    Print project paths and common commands.
    """

    print()
    print("=" * 60)
    print("RAG Roleplay System Project Info")
    print("=" * 60)
    print(f"Project root: {project_root}")
    print(f"App folder:    {project_root / 'app'}")
    print(f"Tests folder:  {project_root / 'tests'}")
    print(f"Scripts:       {project_root / 'scripts'}")
    print(f"pytest.ini:    {project_root / 'pytest.ini'}")
    print()
    print("Common commands:")
    print("python dev.py fast")
    print("python dev.py milvus")
    print("python dev.py integration")
    print("python dev.py all")
    print("python dev.py server")
    print("python dev.py docs")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="RAG Roleplay System developer command runner"
    )

    parser.add_argument(
        "command",
        nargs="?",
        choices=VALID_COMMANDS,
        default="fast",
        help="Command: fast, milvus, integration, all, server, docs, where",
    )

    args = parser.parse_args()

    project_root = get_project_root()
    check_project_root(project_root)

    if args.command in ["fast", "milvus", "integration", "all"]:
        run_test_mode(args.command, project_root)

    elif args.command == "server":
        run_server(project_root)

    elif args.command == "docs":
        open_docs()

    elif args.command == "where":
        show_where(project_root)


if __name__ == "__main__":
    main()