

\# AI-Assisted DevOps Agensi Skill



A local-first DevOps assistant skill for generating, reviewing, and validating Dockerfiles and Kubernetes Deployment and Service manifests.



Built with Python and PyYAML, this project provides reusable templates, static validation tools, and practical DevOps security recommendations.



\## Features



\### Dockerfile Validation

\- Detect missing FROM instructions.

\- Identify potentially dangerous commands.

\- Flag root-user execution.

\- Identify latest image tags.

\- Check requested application ports.

\- Recommend safer Dockerfile practices.



\### Kubernetes Validation

\- Validate YAML structure.

\- Check Deployment and Service configurations.

\- Verify selectors and pod labels.

\- Check container and service ports.

\- Validate replica configuration.

\- Identify missing resource limits.

\- Identify missing security contexts and health probes.

\- Detect duplicate YAML keys.



\### Security and Best Practices

\- Non-root container execution.

\- Least-privilege configuration.

\- Secure handling of credentials.

\- Kubernetes resource management.

\- Health checks and probes.

\- Human approval before deployment operations.



\## Technology Stack



\- Python

\- PyYAML

\- pytest

\- Dockerfile static validation

\- Kubernetes YAML validation



\## Project Structure



&#x20;   ai-assisted-devops-agensi-skill/

&#x20;   ├── SKILL.md

&#x20;   ├── README.md

&#x20;   ├── requirements.txt

&#x20;   ├── requirements-dev.txt

&#x20;   ├── scripts/

&#x20;   │   ├── validate\_dockerfile.py

&#x20;   │   └── validate\_kubernetes.py

&#x20;   ├── templates/

&#x20;   │   ├── Dockerfile.template

&#x20;   │   └── deployment.yaml.template

&#x20;   ├── references/

&#x20;   │   ├── docker\_best\_practices.md

&#x20;   │   ├── kubernetes\_best\_practices.md

&#x20;   │   └── security\_guidelines.md

&#x20;   └── tests/

&#x20;       ├── fixtures/

&#x20;       ├── test\_dockerfile\_validator.py

&#x20;       └── test\_kubernetes\_validator.py



\## Installation



\### Requirements



\- Python 3.10 or later.

\- PyYAML 6.x.



\### Install dependencies



&#x20;   python -m pip install -r requirements.txt



For development and testing:



&#x20;   python -m pip install -r requirements-dev.txt



\## Usage



\### 1. Validate a Dockerfile



&#x20;   python scripts/validate\_dockerfile.py PATH\_TO\_DOCKERFILE



The validator reports errors and warnings related to Dockerfile configuration and security.



\### 2. Validate Kubernetes manifests



&#x20;   python scripts/validate\_kubernetes.py PATH\_TO\_MANIFEST



The validator checks Kubernetes Deployment and Service YAML configurations.



\### 3. Run automated tests



&#x20;   python -m pytest tests -v



\## Templates



The project includes reusable templates:



\- `templates/Dockerfile.template`

\- `templates/deployment.yaml.template`



Review and customize the templates before using them in an application. Replace placeholders and adjust application-specific settings.



\## Validation Scope and Limitations



This project performs focused static validation.



It does not replace:



\- Docker builds or runtime testing.

\- Official Kubernetes schema validation.

\- Kubernetes cluster testing.

\- Container vulnerability scanning.

\- Production deployment verification.



A successful validation does not guarantee that an application will build or run correctly.



\## Safety



This skill is designed for safe local inspection and validation.



\- No automatic cloud provisioning.

\- No automatic Docker image publishing.

\- No automatic Kubernetes deployment.

\- No modification or deletion of existing files without user approval.

\- No intentional exposure of credentials or secrets.



Deployment and infrastructure-changing operations require explicit authorization.



\## License and Attribution



See the LICENSE and NOTICE files for licensing terms and attribution information.



\## Author



Rahul Reddy



GitHub: https://github.com/Rahul-Reddy9
