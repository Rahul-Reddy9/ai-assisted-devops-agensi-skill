import pytest

from scripts.validate_kubernetes import validate_kubernetes


VALID_MANIFEST = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: sample-api
  namespace: default
spec:
  replicas: 2
  selector:
    matchLabels:
      app: sample-api
  template:
    metadata:
      labels:
        app: sample-api
    spec:
      containers:
        - name: api
          image: python:3.12-slim
          ports:
            - name: http
              containerPort: 8000
              protocol: TCP
          resources:
            requests:
              cpu: "100m"
              memory: "128Mi"
            limits:
              cpu: "500m"
              memory: "512Mi"
          securityContext:
            runAsNonRoot: true
            runAsUser: 10001
            allowPrivilegeEscalation: false
          livenessProbe:
            httpGet:
              path: /health
              port: http
          readinessProbe:
            httpGet:
              path: /ready
              port: http
---
apiVersion: v1
kind: Service
metadata:
  name: sample-api
  namespace: default
spec:
  type: ClusterIP
  selector:
    app: sample-api
  ports:
    - name: http
      port: 80
      targetPort: http
      protocol: TCP
"""


def test_valid_manifest_has_no_issues():
    errors, warnings = validate_kubernetes(VALID_MANIFEST)

    assert errors == []
    assert warnings == []


def test_empty_manifest_is_rejected():
    errors, warnings = validate_kubernetes("")

    assert any("empty" in error.lower() for error in errors)
    assert warnings == []


def test_invalid_yaml_is_rejected():
    content = """
apiVersion: apps/v1
kind: Deployment
metadata:
  name: [invalid
"""
    errors, _ = validate_kubernetes(content)

    assert any("Invalid YAML" in error for error in errors)


def test_duplicate_yaml_key_is_rejected():
    content = VALID_MANIFEST.replace(
        "  replicas: 2",
        "  replicas: 2\n  replicas: 3",
    )
    errors, _ = validate_kubernetes(content)

    assert any("Duplicate YAML key" in error for error in errors)


def test_missing_service_is_rejected():
    deployment_only = VALID_MANIFEST.split("---")[0]
    errors, _ = validate_kubernetes(deployment_only)

    assert any("exactly 2" in error for error in errors)


def test_mismatched_deployment_selector_is_rejected():
    content = VALID_MANIFEST.replace(
        "      app: sample-api\n  template:",
        "      app: different-app\n  template:",
        1,
    )
    errors, _ = validate_kubernetes(content)

    assert any(
        "selector.matchLabels" in error for error in errors
    )


def test_mismatched_service_selector_is_rejected():
    content = VALID_MANIFEST.replace(
        "  selector:\n    app: sample-api\n  ports:",
        "  selector:\n    app: different-app\n  ports:",
    )
    errors, _ = validate_kubernetes(content)

    assert any("Service selector" in error for error in errors)


def test_invalid_replicas_are_rejected():
    content = VALID_MANIFEST.replace("  replicas: 2", "  replicas: 0")
    errors, _ = validate_kubernetes(content)

    assert any("replicas" in error for error in errors)


def test_boolean_replicas_are_rejected():
    content = VALID_MANIFEST.replace("  replicas: 2", "  replicas: true")
    errors, _ = validate_kubernetes(content)

    assert any("replicas" in error for error in errors)


def test_invalid_container_port_is_rejected():
    content = VALID_MANIFEST.replace(
        "containerPort: 8000",
        "containerPort: 70000",
    )
    errors, _ = validate_kubernetes(content)

    assert any("containerPort" in error for error in errors)


def test_mismatched_service_target_port_is_rejected():
    content = VALID_MANIFEST.replace(
        "targetPort: http",
        "targetPort: 9000",
    )
    errors, _ = validate_kubernetes(content)

    assert any("targetPort 9000" in error for error in errors)


def test_missing_security_recommendations_generate_warnings():
    content = VALID_MANIFEST.replace(
        """          resources:
            requests:""",
        """          resources:
            requests:""",
    ).replace(
        """          securityContext:
            runAsNonRoot: true
            runAsUser: 10001
            allowPrivilegeEscalation: false
          livenessProbe:
            httpGet:
              path: /health
              port: http
          readinessProbe:
            httpGet:
              path: /ready
              port: http
""",
        "",
    )

    errors, warnings = validate_kubernetes(content)

    assert errors == []
    assert any("securityContext" in warning for warning in warnings)
    assert any("livenessProbe" in warning for warning in warnings)
    assert any("readinessProbe" in warning for warning in warnings)


def test_latest_container_image_generates_warning():
    content = VALID_MANIFEST.replace(
        "image: python:3.12-slim",
        "image: python:latest",
    )
    errors, warnings = validate_kubernetes(content)

    assert errors == []
    assert any(":latest" in warning for warning in warnings)


def test_invalid_node_port_is_rejected():
    content = VALID_MANIFEST.replace(
        "type: ClusterIP",
        "type: NodePort",
    ).replace(
        "targetPort: http",
        "targetPort: http\n      nodePort: 28000",
    )
    errors, _ = validate_kubernetes(content)

    assert any("nodePort" in error for error in errors)


def test_bom_is_supported():
    errors, warnings = validate_kubernetes("\ufeff" + VALID_MANIFEST)

    assert errors == []
    assert warnings == []
