import argparse
import subprocess
import sys
from pathlib import Path


VALID_MODES = ["fast", "integration", "milvus", "all"]


def get_project_root() -> Path:
    """
    Current file:
        scripts/test_all.py

    Project root:
        rag-roleplay-system
    """
    script_path = Path(__file__).resolve()
    scripts_dir = script_path.parent
    project_root = scripts_dir.parent
    return project_root


def check_project_root(project_root: Path) -> None:
    """
    Make sure this script is inside the correct project.

    Required:
    - pytest.ini
    - tests/
    """

    pytest_ini = project_root / "pytest.ini"
    tests_dir = project_root / "tests"

    if not pytest_ini.exists():
        print()
        print("=" * 60)
        print("ERROR: pytest.ini not found.")
        print(f"Expected path: {pytest_ini}")
        print("This script may not be inside the project folder.")
        print("=" * 60)
        sys.exit(1)

    if not tests_dir.exists():
        print()
        print("=" * 60)
        print("ERROR: tests folder not found.")
        print(f"Expected path: {tests_dir}")
        print("This script may not be inside the project folder.")
        print("=" * 60)
        sys.exit(1)


def run_pytest(name: str, marker: str, project_root: Path) -> None:
    """
    Run one pytest marker group.
    """

    command = [
        sys.executable,
        "-m",
        "pytest",
        "-q",
        "tests",
        "-m",
        marker,
        "-s",
    ]

    print()
    print("=" * 60)
    print(f"Start test: {name}")
    print(f"Project root: {project_root}")
    print("Command:", " ".join(command))
    print("=" * 60)
    print()

    result = subprocess.run(
        command,
        cwd=project_root,
    )

    if result.returncode != 0:
        print()
        print("=" * 60)
        print(f"FAILED: {name}")
        print(f"Exit code: {result.returncode}")
        print("=" * 60)
        sys.exit(result.returncode)

    print()
    print("=" * 60)
    print(f"PASSED: {name}")
    print("=" * 60)


def resolve_mode(args) -> str:
    """
    Support both styles:

    1. python scripts/test_all.py --mode fast
    2. python scripts/test_all.py fast

    If both are provided, --mode wins.
    """

    if args.mode is not None:
        return args.mode

    if args.positional_mode is not None:
        return args.positional_mode

    return "fast"


def main():
    parser = argparse.ArgumentParser(
        description="RAG Roleplay System test runner"
    )

    parser.add_argument(
        "positional_mode",
        nargs="?",
        choices=VALID_MODES,
        help="Test mode: fast, integration, milvus, or all",
    )

    parser.add_argument(
        "--mode",
        choices=VALID_MODES,
        default=None,
        help="Test mode: fast, integration, milvus, or all",
    )

    args = parser.parse_args()
    mode = resolve_mode(args)

    project_root = get_project_root()
    check_project_root(project_root)

    print()
    print("=" * 60)
    print("RAG Roleplay System Test Runner")
    print(f"Selected mode: {mode}")
    print(f"Project root: {project_root}")
    print("=" * 60)

    if mode == "fast":
        run_pytest(
            name="Fast mock tests",
            marker="fast",
            project_root=project_root,
        )

    elif mode == "integration":
        run_pytest(
            name="Integration tests",
            marker="integration",
            project_root=project_root,
        )

    elif mode == "milvus":
        run_pytest(
            name="Milvus connection tests",
            marker="milvus",
            project_root=project_root,
        )

    elif mode == "all":
        run_pytest(
            name="Fast mock tests",
            marker="fast",
            project_root=project_root,
        )

        run_pytest(
            name="Milvus connection tests",
            marker="milvus",
            project_root=project_root,
        )

        run_pytest(
            name="Integration tests",
            marker="integration",
            project_root=project_root,
        )

    print()
    print("=" * 60)
    print(f"ALL SELECTED TESTS PASSED: {mode}")
    print("=" * 60)


if __name__ == "__main__":
    main()