import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _readme_text() -> str:
    return (ROOT / "README.md").read_text(encoding="utf-8")


def _markdown_section(text: str, heading: str) -> str:
    match = re.search(rf"^## {re.escape(heading)}\s*$", text, flags=re.MULTILINE)
    assert match is not None, f"README is missing the '## {heading}' section"
    next_heading = re.search(r"^## ", text[match.end() :], flags=re.MULTILINE)
    end = match.end() + next_heading.start() if next_heading else len(text)
    return text[match.end() : end]


def _fenced_code_blocks(section: str) -> list[str]:
    return re.findall(r"```(?:\w+)?\n(.*?)```", section, flags=re.DOTALL)


def test_readme_test_workflow_installs_requirements_before_pytest_after_activation():
    # Arrange
    section = _markdown_section(_readme_text(), "Run tests")
    pytest_blocks = [block for block in _fenced_code_blocks(section) if "pytest" in block]

    # Act / Assert
    assert pytest_blocks, "README should document the commands used to run pytest"
    for block in pytest_blocks:
        commands = [line.strip() for line in block.splitlines() if line.strip()]
        install_index = commands.index("python -m pip install -r requirements.txt")
        pytest_index = commands.index("pytest")
        activation_index = next(
            index for index, command in enumerate(commands) if ".venv" in command and "activate" in command.lower()
        )

        assert activation_index < install_index < pytest_index


def test_readme_local_workflow_installs_requirements_before_starting_app():
    # Arrange
    section = _markdown_section(_readme_text(), "Run locally")
    block = _fenced_code_blocks(section)[0]
    commands = [line.strip() for line in block.splitlines() if line.strip()]

    # Act
    install_index = commands.index("python -m pip install -r requirements.txt")
    uvicorn_index = commands.index("uvicorn app.main:app --reload")

    # Assert
    assert "python -m venv .venv" in commands
    assert any(".venv" in command and "activate" in command.lower() for command in commands[:install_index])
    assert install_index < uvicorn_index


def test_requirements_include_dependencies_needed_for_fastapi_test_collection():
    # Arrange
    required_packages = {"fastapi", "httpx", "pytest", "pytest-asyncio", "sqlalchemy", "pydantic"}
    requirements_text = (ROOT / "requirements.txt").read_text(encoding="utf-8")

    # Act
    installed_package_names = {
        re.split(r"[<>=!~]", line.strip(), maxsplit=1)[0].lower()
        for line in requirements_text.splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }

    # Assert
    assert required_packages.issubset(installed_package_names)
