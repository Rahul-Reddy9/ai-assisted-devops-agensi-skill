#!/usr/bin/env python3
"""Static Kubernetes Deployment and Service manifest validator."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import Any

import yaml


class DuplicateKeyError(yaml.YAMLError):
    """Raised when a YAML mapping contains duplicate keys."""


class UniqueKeySafeLoader(yaml.SafeLoader):
    """Safe YAML loader that rejects duplicate mapping keys."""


def construct_unique_mapping(
    loader: UniqueKeySafeLoader,
    node: yaml.MappingNode,
    deep: bool = False,
) -> dict:
    loader.flatten_mapping(node)
    mapping = {}

    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)

        try:
            duplicate = key in mapping
        except TypeError as exc:
            raise DuplicateKeyError(
                f"Unhashable YAML mapping key: {key!r}"
            ) from exc

        if duplicate:
            raise DuplicateKeyError(f"Duplicate YAML key: {key!r}")

        mapping[key] = loader.construct_object(value_node, deep=deep)

    return mapping


UniqueKeySafeLoader.add_constructor(
    yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
    construct_unique_mapping,
)


def is_strict_integer(value: Any) -> bool:
    """Reject booleans, which are subclasses of int in Python."""
    return type(value) is int


def validate_kubernetes(content: str) -> tuple[list[str], list[str]]:
    """Return validation errors and security/configuration warnings."""
    errors: list[str] = []
    warnings: list[str] = []

    content = content.lstrip("\ufeff")

    if not content.strip():
        return ["Kubernetes manifest is empty."], warnings

    try:
        documents = list(
            yaml.load_all(content, Loader=UniqueKeySafeLoader)
        )
    except yaml.YAMLError as exc:
        return [f"Invalid YAML: {exc}"], warnings

    documents = [doc for doc in documents if doc is not None]

    if not documents:
        return ["No Kubernetes resources found."], warnings

    for index, document in enumerate(documents, start=1):
        if not isinstance(document, dict):
            errors.append(
                f"Document {index} must be a YAML mapping/object."
            )

    if errors:
        return errors, warnings

    if len(documents) != 2:
        errors.append(
            f"Expected exactly 2 resource documents "
            f"(one Deployment and one Service); found {len(documents)}."
        )
        return errors, warnings

    deployments = [
        doc for doc in documents if doc.get("kind") == "Deployment"
    ]
    services = [
        doc for doc in documents if doc.get("kind") == "Service"
    ]

    if len(deployments) != 1:
        errors.append(
            f"Expected exactly one Deployment; found {len(deployments)}."
        )

    if len(services) != 1:
        errors.append(
            f"Expected exactly one Service; found {len(services)}."
        )

    if errors:
        return errors, warnings

    deployment = deployments[0]
    service = services[0]

    if deployment.get("apiVersion") != "apps/v1":
        errors.append("Deployment apiVersion must be apps/v1.")

    if service.get("apiVersion") != "v1":
        errors.append("Service apiVersion must be v1.")

    def validate_metadata(resource: dict, resource_name: str) -> dict:
        metadata = resource.get("metadata")

        if not isinstance(metadata, dict):
            errors.append(f"{resource_name} metadata must be a mapping.")
            return {}

        name = metadata.get("name")

        if not isinstance(name, str) or not re.fullmatch(
            r"[a-z0-9](?:[-a-z0-9]*[a-z0-9])?", name
        ):
            errors.append(
                f"{resource_name} metadata.name must be a valid "
                "lowercase DNS-style name."
            )

        namespace = metadata.get("namespace")

        if namespace is not None:
            if not isinstance(namespace, str) or not re.fullmatch(
                r"[a-z0-9](?:[-a-z0-9]*[a-z0-9])?", namespace
            ):
                errors.append(
                    f"{resource_name} namespace must be a valid "
                    "lowercase DNS-style name."
                )

        return metadata

    deployment_metadata = validate_metadata(deployment, "Deployment")
    service_metadata = validate_metadata(service, "Service")

    deployment_namespace = deployment_metadata.get("namespace", "default")
    service_namespace = service_metadata.get("namespace", "default")

    if deployment_namespace != service_namespace:
        errors.append(
            "Deployment and Service must use the same namespace."
        )

    deployment_spec = deployment.get("spec")

    if not isinstance(deployment_spec, dict):
        errors.append("Deployment spec must be a mapping.")
        deployment_spec = {}

    replicas = deployment_spec.get("replicas", 1)

    if not is_strict_integer(replicas) or replicas < 1:
        errors.append(
            "Deployment replicas must be an integer greater than or equal to 1."
        )

    selector = deployment_spec.get("selector")
    template = deployment_spec.get("template")

    if not isinstance(selector, dict):
        errors.append("Deployment spec.selector must be a mapping.")
        selector = {}

    match_labels = selector.get("matchLabels")

    if not isinstance(match_labels, dict) or not match_labels:
        errors.append(
            "Deployment selector.matchLabels must be a non-empty mapping."
        )
        match_labels = {}

    if not isinstance(template, dict):
        errors.append("Deployment spec.template must be a mapping.")
        template = {}

    pod_metadata = template.get("metadata")

    if not isinstance(pod_metadata, dict):
        errors.append(
            "Deployment pod template metadata must be a mapping."
        )
        pod_metadata = {}

    pod_labels = pod_metadata.get("labels")

    if not isinstance(pod_labels, dict):
        errors.append(
            "Deployment pod template labels must be a mapping."
        )
        pod_labels = {}

    if match_labels and any(
        pod_labels.get(key) != value
        for key, value in match_labels.items()
    ):
        errors.append(
            "Deployment selector.matchLabels must match pod template labels."
        )

    pod_spec = template.get("spec")

    if not isinstance(pod_spec, dict):
        errors.append("Deployment pod template spec must be a mapping.")
        pod_spec = {}

    containers = pod_spec.get("containers")

    if not isinstance(containers, list) or not containers:
        errors.append(
            "Deployment must contain at least one container."
        )
        containers = []

    numeric_ports: set[int] = set()
    named_ports: set[str] = set()
    container_names: set[str] = set()

    for index, container in enumerate(containers, start=1):
        if not isinstance(container, dict):
            errors.append(f"Container #{index} must be a mapping.")
            continue

        name = container.get("name")
        image = container.get("image")

        if not isinstance(name, str) or not name:
            errors.append(f"Container #{index} must have a valid name.")
        elif name in container_names:
            errors.append(f"Duplicate container name: {name}.")
        else:
            container_names.add(name)

        if not isinstance(image, str) or not image.strip():
            errors.append(
                f"Container #{index} must specify a non-empty image."
            )
        elif image.endswith(":latest"):
            warnings.append(
                f"Container '{name or index}' uses the floating ':latest' tag."
            )

        ports = container.get("ports", [])

        if not isinstance(ports, list):
            errors.append(
                f"Container '{name or index}' ports must be a list."
            )
            ports = []

        for port_index, port in enumerate(ports, start=1):
            if not isinstance(port, dict):
                errors.append(
                    f"Container '{name or index}' port #{port_index} "
                    "must be a mapping."
                )
                continue

            number = port.get("containerPort")

            if (
                not is_strict_integer(number)
                or not 1 <= number <= 65535
            ):
                errors.append(
                    f"Container '{name or index}' port #{port_index} "
                    "must have an integer containerPort between 1 and 65535."
                )
            else:
                numeric_ports.add(number)

            port_name = port.get("name")

            if port_name is not None:
                if (
                    not isinstance(port_name, str)
                    or not re.fullmatch(
                        r"[a-z0-9](?:[-a-z0-9]*[a-z0-9])?",
                        port_name,
                    )
                    or len(port_name) > 15
                ):
                    errors.append(
                        f"Container '{name or index}' has invalid port name."
                    )
                else:
                    named_ports.add(port_name)

        resources = container.get("resources")

        if not isinstance(resources, dict):
            warnings.append(
                f"Container '{name or index}' has no resources configuration."
            )
        elif not isinstance(resources.get("limits"), dict):
            warnings.append(
                f"Container '{name or index}' has no resource limits."
            )

        if not isinstance(container.get("securityContext"), dict):
            warnings.append(
                f"Container '{name or index}' has no securityContext."
            )

        if not container.get("livenessProbe"):
            warnings.append(
                f"Container '{name or index}' has no livenessProbe."
            )

        if not container.get("readinessProbe"):
            warnings.append(
                f"Container '{name or index}' has no readinessProbe."
            )

    service_spec = service.get("spec")

    if not isinstance(service_spec, dict):
        errors.append("Service spec must be a mapping.")
        service_spec = {}

    service_selector = service_spec.get("selector")

    if not isinstance(service_selector, dict) or not service_selector:
        errors.append("Service selector must be a non-empty mapping.")
    elif any(
        pod_labels.get(key) != value
        for key, value in service_selector.items()
    ):
        errors.append(
            "Service selector must match Deployment pod template labels."
        )

    service_type = service_spec.get("type", "ClusterIP")

    if service_type not in ("ClusterIP", "NodePort", "LoadBalancer"):
        errors.append(
            f"Unsupported Service type '{service_type}'."
        )

    service_ports = service_spec.get("ports")

    if not isinstance(service_ports, list) or not service_ports:
        errors.append("Service must specify at least one port.")
        service_ports = []

    for index, service_port in enumerate(service_ports, start=1):
        if not isinstance(service_port, dict):
            errors.append(
                f"Service port #{index} must be a mapping."
            )
            continue

        number = service_port.get("port")

        if (
            not is_strict_integer(number)
            or not 1 <= number <= 65535
        ):
            errors.append(
                f"Service port #{index} must be an integer "
                "between 1 and 65535."
            )
            continue

        target = service_port.get("targetPort", number)

        if is_strict_integer(target):
            if not 1 <= target <= 65535:
                errors.append(
                    f"Service targetPort #{index} must be between 1 and 65535."
                )
            elif target not in numeric_ports:
                errors.append(
                    f"Service targetPort {target} does not match "
                    f"a declared Deployment containerPort: {sorted(numeric_ports)}."
                )
        elif isinstance(target, str):
            if target not in named_ports:
                errors.append(
                    f"Service named targetPort '{target}' does not match "
                    f"a declared container port name: {sorted(named_ports)}."
                )
        else:
            errors.append(
                f"Service targetPort #{index} must be an integer or port name."
            )

        protocol = service_port.get("protocol", "TCP")

        if protocol not in ("TCP", "UDP", "SCTP"):
            errors.append(
                f"Service port #{index} has unsupported protocol '{protocol}'."
            )

        node_port = service_port.get("nodePort")

        if service_type == "NodePort" and node_port is not None:
            if (
                not is_strict_integer(node_port)
                or not 30000 <= node_port <= 32767
            ):
                errors.append(
                    f"Service nodePort #{index} must be an integer "
                    "between 30000 and 32767."
                )
        elif service_type != "NodePort" and node_port is not None:
            errors.append(
                "nodePort must not be specified unless Service type is NodePort."
            )

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Validate Kubernetes Deployment and Service YAML manifests."
        )
    )
    parser.add_argument(
        "manifest",
        type=Path,
        help="Path to the Kubernetes YAML manifest.",
    )
    args = parser.parse_args()

    if not args.manifest.is_file():
        print(f"ERROR: Manifest not found: {args.manifest}")
        return 2

    try:
        content = args.manifest.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"ERROR: Could not read manifest: {exc}")
        return 2

    errors, warnings = validate_kubernetes(content)

    print("\n=== KUBERNETES VALIDATION REPORT ===")
    print(f"File: {args.manifest}")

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
