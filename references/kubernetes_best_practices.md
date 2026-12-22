# Kubernetes Best Practices

## Workload configuration
- Use Deployments for stateless replicated workloads.
- Keep selectors consistent with pod-template labels.
- Set an intentional replica count.
- Use meaningful resource names and namespaces.

## Container configuration
- Prefer immutable or pinned image references.
- Configure CPU and memory requests and limits.
- Run containers as non-root where supported.
- Disable privilege escalation.
- Drop unnecessary Linux capabilities.
- Use a read-only root filesystem when the application supports it.

## Reliability
- Configure readiness and liveness probes.
- Use realistic probe paths and timings.
- Set resource requests based on observed application usage.
- Plan graceful shutdown and termination handling.

## Networking
- Use Services to expose workloads inside the cluster.
- Keep Service selectors aligned with pod labels.
- Expose only required ports.
- Use an Ingress or Gateway when external HTTP routing is needed.

## Secrets
- Do not hardcode passwords, API keys, or tokens in manifests.
- Use an appropriate secret-management solution.
- Apply least-privilege access controls.

## Limitations
Static YAML validation does not prove that a manifest will be accepted by
a particular cluster or that the workload will run successfully.
Use cluster-aware validation and review before deployment.
