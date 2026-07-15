import re
from pathlib import Path


WORKFLOW_PATH = Path(__file__).resolve().parents[1] / ".github" / "workflows" / "ci.yml"
REQUIREMENTS_PATH = Path(__file__).resolve().parents[1] / "requirements.txt"


def _workflow_steps():
    steps = []
    current_step = None

    for raw_line in WORKFLOW_PATH.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if line.startswith("- name:"):
            if current_step is not None:
                steps.append(current_step)
            current_step = {"name": line.split(":", 1)[1].strip(), "body": []}
        elif current_step is not None:
            current_step["body"].append(line)

    if current_step is not None:
        steps.append(current_step)

    return steps


def _first_step_index_matching(pattern):
    regex = re.compile(pattern)
    for index, step in enumerate(_workflow_steps()):
        if regex.search("\n".join(step["body"])):
            return index
    raise AssertionError(f"No workflow step matched {pattern!r}")


def test_ci_installs_and_verifies_dependencies_before_running_pytest():
    # Arrange / Act
    install_index = _first_step_index_matching(r"run:\s*pip install -r requirements\.txt\b")
    verify_fastapi_index = _first_step_index_matching(r"run:\s*python -c ['\"]import fastapi['\"]")
    pytest_index = _first_step_index_matching(r"run:\s*pytest\b")

    # Assert
    assert install_index < verify_fastapi_index < pytest_index
    assert len({install_index, verify_fastapi_index, pytest_index}) == 3


def test_ci_fails_fast_on_dependency_setup_errors_before_test_collection():
    # Arrange / Act
    steps_before_pytest = _workflow_steps()[: _first_step_index_matching(r"run:\s*pytest\b")]
    install_step = steps_before_pytest[
        _first_step_index_matching(r"run:\s*pip install -r requirements\.txt\b")
    ]
    requirements = REQUIREMENTS_PATH.read_text(encoding="utf-8").lower().splitlines()

    # Assert
    assert any(line.strip().startswith("fastapi") for line in requirements)
    assert "continue-on-error: true" not in "\n".join(install_step["body"]).lower()
    assert any("import fastapi" in "\n".join(step["body"]) for step in steps_before_pytest)
