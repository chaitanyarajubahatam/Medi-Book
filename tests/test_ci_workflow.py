import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "test.yml"
REQUIREMENTS_PATH = ROOT / "requirements.txt"
README_PATH = ROOT / "README.md"


def _workflow_steps():
    content = WORKFLOW_PATH.read_text(encoding="utf-8")
    blocks = re.split(r"\n\s*-\s+name:\s*", "\n" + content)[1:]
    steps = []
    for block in blocks:
        lines = block.splitlines()
        name = lines[0].strip().strip('"\'')
        run_match = re.search(r"^\s*run:\s*(.+)$", block, re.MULTILINE)
        steps.append({"name": name, "run": run_match.group(1).strip() if run_match else ""})
    return steps


def test_ci_installs_requirements_before_running_pytest():
    # Arrange
    steps = _workflow_steps()
    run_commands = [step["run"] for step in steps]

    # Act
    install_index = next(
        index
        for index, command in enumerate(run_commands)
        if "pip install -r requirements.txt" in command
    )
    pytest_index = next(
        index for index, command in enumerate(run_commands) if command == "pytest"
    )

    # Assert
    assert install_index < pytest_index
    assert not any(command == "pytest" for command in run_commands[:install_index])


def test_requirements_include_packages_needed_by_existing_fastapi_tests():
    # Arrange
    requirements = REQUIREMENTS_PATH.read_text(encoding="utf-8").lower()

    # Act / Assert
    for package in ("fastapi", "httpx", "pytest", "pytest-asyncio"):
        assert re.search(rf"^{package}([=<>!~]=|\b)", requirements, re.MULTILINE)


def test_readme_ci_note_documents_dependency_install_before_pytest():
    # Arrange
    readme = README_PATH.read_text(encoding="utf-8").lower()
    ci_section = readme.split("## ci", maxsplit=1)[1]

    # Act / Assert
    assert "requirements.txt" in ci_section
    assert "pytest" in ci_section
    assert ci_section.index("requirements.txt") < ci_section.index("pytest")
