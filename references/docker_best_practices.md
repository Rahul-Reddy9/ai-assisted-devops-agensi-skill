# Docker Best Practices

## Image selection
- Prefer maintained, minimal base images.
- Avoid floating `latest` tags in production.
- Pin image versions and consider image digests for reproducibility.

## Build practices
- Use multi-stage builds when they reduce the production image.
- Copy dependency manifests before application source to improve caching.
- Avoid copying secrets into image layers.
- Use .dockerignore to exclude unnecessary files.
- Avoid downloading and executing unverified scripts during builds.

## Runtime security
- Run as a non-root user.
- Avoid privileged containers.
- Use only the permissions and capabilities the application needs.
- Keep the container filesystem read-only where practical.
- Do not store credentials in Dockerfiles or image layers.

## Operations
- Send application logs to stdout and stderr.
- Define health checks.
- Set resource constraints in the deployment environment.
- Scan images using a trusted vulnerability scanner.

## Limitations
These are general recommendations. Validate application compatibility and
your organization's security requirements before applying them.
