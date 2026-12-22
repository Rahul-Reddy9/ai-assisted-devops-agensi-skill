#!/usr/bin/env python3
"""Static Dockerfile security and configuration checks."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path


def validate_dockerfile(content: str, requested_port: int | None = None) -> tuple[list[str], list[str]]:
    """Return (errors, warnings) found in Dockerfile content."""
    content = content.lstrip("\ufeff")
    errors: list[str] = []
    warnings: list[str] = []

    if not content.strip():
        return ["Dockerfile is empty."], warnings

    # Ignore comments and blank lines.
    lines = [
        (number, line.strip())
        for number, line in enumerate(content.splitlines(), start=1)
        if line.strip() and not line.lstrip().startswith("#")
    ]

    instructions = [
        (number, re.match(r"^([A-Za-z]+)\s+(.*)$", line))
        for number, line in lines
    ]

    instructions = [
        (number, match.group(1).upper(), match.group(2).strip())
        for number, match in instructions
        if match
    ]

    from_instructions = [
        (number, argument)
        for number, instruction, argument in instructions
        if instruction == "FROM"
    ]

    if not from_instructions:
        errors.append("Missing required FROM instruction.")
        return errors, warnings

    # Identify the final build stage.
    stage_start = from_instructions[-1][0]
    final_stage = [
        (number, instruction, argument)
        for number, instruction, argument in instructions
        if number >= stage_start
    ]

    final_users = [
        argument
        for _, instruction, argument in final_stage
        if instruction == "USER"
    ]

    if not final_users:
        warnings.append("Final build stage has no explicit USER instruction; it may run as root.")
    elif final_users[-1].split()[0].lower() in {"root", "0"}:
        warnings.append("Final build stage explicitly runs as root.")

    # Check all FROM instructions for floating latest tags.
    for number, argument in from_instructions:
        image = argument.split()[0]
        if image.endswith(":latest"):
            warnings.append(f"Line {number}: base image uses the floating ':latest' tag.")

    # Check instruction content for potentially unsafe commands.
    for number, line in lines:
        lower = line.lower()

        if re.search(r"\brm\s+-rf\s+/(?:\s|$)", lower):
            errors.append(f"Line {number}: dangerous command 'rm -rf /' detected.")

        if re.search(r"\bchmod\s+777\s+/(?:\s|$)", lower):
            errors.append(f"Line {number}: dangerous command 'chmod 777 /' detected.")

        if re.search(r"\bsudo\b", lower):
            warnings.append(f"Line {number}: sudo is used inside the Dockerfile.")

        if re.search(r"\b(?:curl|wget)\b.*\|\s*(?:sh|bash)\b", lower):
            warnings.append(
                f"Line {number}: downloading and executing a remote script directly is risky."
            )

    # Check requested application port against EXPOSE instructions.
    if requested_port is not None:
        exposed_ports: set[int] = set()

        for _, instruction, argument in instructions:
            if instruction == "EXPOSE":
                for item in argument.split():
                    port_text = item.split("/")[0]
                    if port_text.isdigit():
                        exposed_ports.add(int(port_text))

        if requested_port not in exposed_ports:
            warnings.append(
                f"Requested port {requested_port} is not declared in an EXPOSE instruction."
            )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Perform static security and configuration checks on a Dockerfile."
    )
    parser.add_argument(
        "dockerfile",
        type=Path,
        help="Path to the Dockerfile to inspect.",
    )
    parser.add_argument(
        "--port",
        type=int,
        help="Optional application port that should appear in EXPOSE.",
    )
    args = parser.parse_args()

    if args.port is not None and not 1 <= args.port <= 65535:
        print("ERROR: --port must be between 1 and 65535.")
        return 2

    if not args.dockerfile.is_file():
        print(f"ERROR: Dockerfile not found: {args.dockerfile}")
        return 2

    try:
        content = args.dockerfile.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"ERROR: Could not read Dockerfile: {exc}")
        return 2

    errors, warnings = validate_dockerfile(content, args.port)

    print("\n=== DOCKERFILE VALIDATION REPORT ===")
    print(f"File: {args.dockerfile}")

    if errors:
        print("\nERRORS:")
        for item in errors:
            print(f"  [ERROR] {item}")

    if warnings:
        print("\nWARNINGS:")
        for item in warnings:
            print(f"  [WARNING] {item}")

    if not errors and not warnings:
        print("\n[PASS] No issues detected by the configured static checks.")

    print("\n=== SUMMARY ===")
    print(f"Errors:   {len(errors)}")
    print(f"Warnings: {len(warnings)}")

    if errors:
        print("Result: FAILED")
        return 1

    print("Result: PASSED (review warnings if present)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
