import pytest

from scripts.validate_dockerfile import validate_dockerfile


def test_valid_dockerfile_has_no_issues():
    content = """
FROM python:3.12-slim
WORKDIR /app
COPY . .
EXPOSE 8000
USER 10001
CMD ["python", "app.py"]
"""
    errors, warnings = validate_dockerfile(content, requested_port=8000)

    assert errors == []
    assert warnings == []


def test_empty_dockerfile_is_rejected():
    errors, warnings = validate_dockerfile("")

    assert any("empty" in error.lower() for error in errors)
    assert warnings == []


def test_missing_from_instruction_is_rejected():
    content = """
WORKDIR /app
COPY . .
CMD ["python", "app.py"]
"""
    errors, _ = validate_dockerfile(content)

    assert any("FROM" in error for error in errors)


def test_comment_does_not_count_as_from_instruction():
    content = """
# FROM python:3.12-slim
WORKDIR /app
"""
    errors, _ = validate_dockerfile(content)

    assert any("FROM" in error for error in errors)


def test_latest_image_generates_warning():
    content = """
FROM python:latest
USER 10001
"""
    _, warnings = validate_dockerfile(content)

    assert any(":latest" in warning for warning in warnings)


def test_missing_user_generates_warning():
    content = """
FROM python:3.12-slim
CMD ["python", "app.py"]
"""
    _, warnings = validate_dockerfile(content)

    assert any("USER" in warning for warning in warnings)


def test_root_user_generates_warning():
    content = """
FROM python:3.12-slim
USER root
"""
    _, warnings = validate_dockerfile(content)

    assert any("root" in warning.lower() for warning in warnings)


def test_multistage_build_checks_final_stage_user():
    content = """
FROM python:3.12-slim AS builder
USER root
RUN pip install package

FROM python:3.12-slim
COPY --from=builder /app /app
CMD ["python", "app.py"]
"""
    _, warnings = validate_dockerfile(content)

    assert any("final build stage" in warning.lower() for warning in warnings)


def test_multistage_build_accepts_non_root_final_user():
    content = """
FROM python:3.12-slim AS builder
USER root

FROM python:3.12-slim
COPY --from=builder /app /app
USER 10001
CMD ["python", "app.py"]
"""
    _, warnings = validate_dockerfile(content)

    assert not any("final build stage" in warning.lower() for warning in warnings)


@pytest.mark.parametrize(
    "command",
    [
        "RUN rm -rf /",
        "RUN chmod 777 /",
    ],
)
def test_dangerous_commands_are_errors(command):
    content = f"""
FROM python:3.12-slim
{command}
USER 10001
"""
    errors, _ = validate_dockerfile(content)

    assert errors


def test_sudo_generates_warning():
    content = """
FROM python:3.12-slim
RUN sudo apt-get update
USER 10001
"""
    _, warnings = validate_dockerfile(content)

    assert any("sudo" in warning.lower() for warning in warnings)


def test_download_and_execute_generates_warning():
    content = """
FROM python:3.12-slim
RUN curl https://example.com/install.sh | sh
USER 10001
"""
    _, warnings = validate_dockerfile(content)

    assert any("remote script" in warning.lower() for warning in warnings)


def test_exposed_requested_port_is_accepted():
    content = """
FROM python:3.12-slim
EXPOSE 8000/tcp
USER 10001
"""
    _, warnings = validate_dockerfile(content, requested_port=8000)

    assert not any("Requested port" in warning for warning in warnings)


def test_missing_requested_port_generates_warning():
    content = """
FROM python:3.12-slim
EXPOSE 8080
USER 10001
"""
    _, warnings = validate_dockerfile(content, requested_port=8000)

    assert any("Requested port 8000" in warning for warning in warnings)


def test_bom_is_supported():
    content = "\ufeffFROM python:3.12-slim\nUSER 10001\n"
    errors, warnings = validate_dockerfile(content)

    assert errors == []
    assert warnings == []
