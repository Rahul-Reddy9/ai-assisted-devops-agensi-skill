
---
name: ai-assisted-devops
description: Generate, review, and statically validate Dockerfiles and Kubernetes Deployment and Service manifests. Provides reusable DevOps templates, security recommendations, and safe local validation without requiring paid APIs.
---

# AI-Assisted DevOps Skill

## Overview

AI-Assisted DevOps helps developers create, review, and validate common DevOps configuration files using local Python scripts and reusable templates.

The skill focuses on Dockerfile quality, Kubernetes configuration, security recommendations, and safe DevOps practices.

It is designed to work locally without requiring paid AI APIs or cloud infrastructure.

## Core Capabilities

### 1. Dockerfile Generation and Review

- Generate Dockerfiles using the provided template.
- Review existing Dockerfiles for common configuration problems.
- Identify missing FROM instructions.
- Detect potentially dangerous commands.
- Identify root-user execution and missing non-root configuration.
- Flag the use of unpinned or latest image tags.
- Check whether a requested application port is exposed.
- Recommend safer Dockerfile practices.

Template: `templates/Dockerfile.template`

Validator: `scripts/validate_dockerfile.py`

### 2. Kubernetes Manifest Generation and Review

- Generate Kubernetes Deployment and Service manifests.
- Review YAML structure and required fields.
- Check Deployment selectors and pod labels.
- Check container images and ports.
- Validate Service selectors and target ports.
- Check replica configuration.
- Identify missing resource requests and limits.
- Identify missing security contexts and health probes.
- Detect duplicate YAML keys and malformed YAML.

Template: `templates/deployment.yaml.template`

Validator: `scripts/validate_kubernetes.py`

### 3. DevOps Security Recommendations

The skill promotes:

- Non-root container execution.
- Least-privilege access.
- Resource requests and limits.
- Kubernetes security contexts.
- Readiness and liveness probes.
- Avoiding hardcoded credentials.
- Safer image-tag practices.
- Secure handling of configuration files.
- Human approval before infrastructure changes.

## Requirements

- Python 3.10 or later.
- PyYAML 6.x.
- Docker and kubectl are optional and are not required for static validation.

Install the required dependencies:

`python -m pip install -r requirements.txt`

## Usage Instructions

### Dockerfile Validation

1. Provide the existing Dockerfile or create one using `templates/Dockerfile.template`.
2. Review the application-specific paths, dependencies, startup command, and exposed port.
3. Run the validator:

`python scripts/validate_dockerfile.py PATH_TO_DOCKERFILE`

4. Review all errors and warnings.
5. Correct the identified problems.
6. Run the validator again.

### Kubernetes Manifest Validation

1. Use `templates/deployment.yaml.template` as the starting point.
2. Replace `__APP_NAME__` with a valid application name.
3. Replace `__IMAGE__` with the intended container image.
4. Adjust replicas, ports, resource limits, and health-check paths to match the application.
5. Save the completed manifest.
6. Run:

`python scripts/validate_kubernetes.py PATH_TO_MANIFEST`

7. Review the validation output and address the reported problems.

## References

Use these documentation files when generating or reviewing configurations:

- `references/docker_best_practices.md`
- `references/kubernetes_best_practices.md`
- `references/security_guidelines.md`

Follow the relevant recommendations while preserving application-specific requirements.

## Safe Operation Rules

1. Prefer read-only inspection of existing project files.
2. Never overwrite or delete user files without explicit approval.
3. Before modifying an existing configuration, explain the proposed changes.
4. Preserve existing application functionality and configuration wherever possible.
5. Show the proposed changes or a diff before applying modifications.
6. Do not expose credentials, API keys, tokens, or private configuration values.
7. Do not automatically build or push Docker images.
8. Do not automatically deploy Kubernetes resources.
9. Do not execute `kubectl apply`, `kubectl delete`, or other infrastructure-changing commands without explicit user authorization.
10. Keep cloud provisioning separate from local static validation.

## Validation Limitations

These validators perform focused static checks using Python and YAML parsing.

They are not replacements for:

- The official Dockerfile parser or Docker build process.
- Kubernetes API-server validation.
- Kubernetes cluster testing.
- Container vulnerability scanning.
- Runtime security testing.
- Production deployment verification.

A successful validation result does not guarantee that an application will build, start, or run correctly.

Always review generated configurations and test them in an appropriate environment.

## Expected Output

For Dockerfile and Kubernetes validation, provide:

- Validation status.
- Errors that must be corrected.
- Warnings that should be reviewed.
- Relevant line numbers where available.
- Suggested corrections.
- Security recommendations.
- Remaining limitations.

Keep findings clear, actionable, and evidence-based.

## Project Structure

- `SKILL.md` - Main instructions for the AI agent.
- `scripts/` - Local static validation scripts.
- `templates/` - Reusable Dockerfile and Kubernetes templates.
- `references/` - DevOps and security guidance.
- `tests/` - Automated tests and validation fixtures.
- `requirements.txt` - Runtime dependencies.
- `requirements-dev.txt` - Development and testing dependencies.

## Operating Principle

Generate useful configurations, validate them locally, explain findings clearly, and keep the developer in control of all modifications and deployment operations.
