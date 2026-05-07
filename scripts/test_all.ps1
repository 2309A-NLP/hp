import argparse
import subprocess
import sys
from pathlib import Path


def get_project_root() -> Path:
    """
    当前文件位置：
        scripts/test_all.py

    项目根目录：
        rag-roleplay-system
    """
    script_path = Path(__file__).resolve()
    scripts_dir = script_path.parent
    project_root = scripts_dir.parent
    return project_root


def run_pytest(name: str, marker: str, project_root: Path) -> None:
    """
    执行一组 pytest marker 测试。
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


def main():
    parser = argparse.ArgumentParser(
        description="RAG Roleplay System test runner"
    )

    parser.add_argument(
        "--mode",
        choices=["fast", "integration", "milvus", "all"],
        default="fast",
        help="Choose which test group to run",
    )

    args = parser.parse_args()

    project_root = get_project_root()

    if args.mode == "fast":
        run_pytest(
            name="Fast mock tests",
            marker="fast",
            project_root=project_root,
        )

    elif args.mode == "integration":
        run_pytest(
            name="Integration tests",
            marker="integration",
            project_root=project_root,
        )

    elif args.mode == "milvus":
        run_pytest(
            name="Milvus connection tests",
            marker="milvus",
            project_root=project_root,
        )

    elif args.mode == "all":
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
    print(f"ALL SELECTED TESTS PASSED: {args.mode}")
    print("=" * 60)


if __name__ == "__main__":
    main()