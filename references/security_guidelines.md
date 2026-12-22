# DevOps Security Guidelines

## Least privilege
- Use non-root application users where possible.
- Avoid privileged containers and unnecessary capabilities.
- Restrict service accounts and access permissions.

## Secrets management
- Never commit credentials, private keys, or tokens.
- Do not place secrets in Docker build arguments or image layers.
- Use approved secret stores and controlled injection mechanisms.
- Redact sensitive values from logs and diagnostic output.

## Safe automation
- Inspect files before modifying them.
- Explain proposed changes before applying them.
- Obtain explicit user approval before executing deployment actions.
- Never run destructive commands without explicit authorization.
- Do not automatically run docker push or kubectl apply.

## Validation
- Report errors separately from warnings.
- Explain why a finding matters.
- Recommend a concrete remediation.
- Do not claim that static checks guarantee security.
- Escalate uncertain or high-impact findings for human review.

## Scope
These guidelines provide general engineering recommendations.
Follow the organization's security policies and deployment procedures.
