**Flask App CICD on AWS with Jenkins and Docker**

A production-ready Flask web application demonstrating modern DevOps practices including CI/CD pipelines, containerization, infrastructure as code, and security best practices.

**Project Overview**
This project showcases a complete DevOps workflow for a Flask application with:
- Automated CI/CD Pipeline using Jenkins
- Containerization with Docker and multi-stage builds
- Security Scanning at multiple stages (SAST, dependency scanning, container scanning)
- Infrastructure Provisioning with Terraform 
- Configuration Management with Ansible 
- Reverse Proxy setup with Nginx
- Code Quality checks and test coverage enforcement

**Tools used**
- Python 3.11, Flask 3.0.0
- Jenkins
- Docker, Docker Compose
- Trivy, Bandit, and Safety
- Pylint, Pytest and Coverage
- Terraform
- Ansible
- Nginx (reverse proxy)
- Docker Hub

**Application Features**
- Welcome Endpoint (/) - Returns app status and visit count
- Health Check (/health) - Container health monitoring
- Visit Tracking (/visits) - Tracks and displays recent visits
- App Info (/info) - Application metadata and version 

**CI/CD Pipeline Features**
- Automated code checkout and environment setup
- Dependency vulnerability scanning (Safety)
- Static Application Security Testing/SAST (Bandit)
- Code quality analysis (Pylint, minimum 7/10 score)
- Automated testing with coverage reports (80% threshold)
- Multi-stage Docker image builds with security hardening
- Container vulnerability scanning (Trivy)
- Automated Docker Hub image publishing
- Zero-downtime deployment
- Comprehensive security compliance reporting

**Security Features**
- Non-root user execution in containers
- Read-only filesystem
- Dropped capabilities (principle of least privilege)
- No new privileges security option
- Multi-stage builds for minimal attack surface
- Automated vulnerability scanning at multiple stages
- Security scan thresholds that fail builds when exceeded

**Getting Started**

**Prereq**
- Python 3.11+
- Docker and Docker Compose
- Jenkins
- Git

**Installation**

1. Clone the repository:
    git clone https://gitlab.com/olasehindeo3/flask-cicd-demo
    cd Flask-CICD-Demo
2. Set up Python virtual environment
    python3 -m venv venv
    source venv/bin/activate  (Windows: venv\Scripts\activate)
    pip install --upgrade pip
    pip install -r requirements.txt
3. Run locally (development)
    python app.py
   (Application will be available at http://localhost:5000)
   OR
   Run with Docker Compose (production-like)
    docker-compose up -d
   (Application: http://localhost:80)
   (Direct Flask app: http://localhost:5000)

**- Jenkins Setup**

This project includes a pre-configured Jenkins Docker setup with all required tools.

_Navigate to jenkins directory_
cd jenkins

_Start Jenkins_
docker-compose up -d

_Get admin password_
docker exec jenkins-cicd cat /var/jenkins_home/secrets/initialAdminPassword

_Access at http://localhost:8080_

_For detailed Jenkins setup instructions, see [jenkins/README.md](jenkins/README.md)_

**Included Tools**
- Python 3, Docker, Git
- Trivy (security scanning)
- Terraform (infrastructure)
- Ansible (configuration)
- AWS CLI

_Python security tools (Safety, Bandit, Pylint, pytest, coverage) are installed automatically in the pipeline._

**- Jenkins Pipeline Setup**

_Set up Credentials (DockerHub and Git)_

    Go to Jenkins → Manage Jenkins → Credentials
    Add new credentials:
    - (Dockerhub)
        Kind: Username with password
        ID: dockerhub-credentials
        Username: Your Docker Hub username
        Password: Your Docker Hub token
    - (Git)
        Kind: Username with password
        ID: gitlab-creds
        Username: Your gitlab username
        Password: Your gitlab token/password

_Create Jenkins Pipeline_

1. Create a new Pipeline job
2. Configure SCM to point to your Git repository
3. Set Pipeline script from SCM
4. Point to Jenkinsfile in repository

_Environment Variables_

The pipeline uses these environment variables (configured in Jenkinsfile):

 - DOCKER_IMAGE: Docker Hub image name
 - DOCKER_TAG: Build number used for tagging
 - COVERAGE_THRESHOLD: Minimum code coverage (80%)
 - DOCKER_REGISTRY: Docker Hub registry
 - DOCKER_CREDENTIALS_ID: Docker Hub login credentials
 - TRIVY_VERSION: Trivy version
 - SAFETY_CHECK: Conduct safety check

**- Pipeline Stages**
The Jenkins pipeline includes the following stages:

1. Checkout - Clone the repository
2. Setup Python Environment - Create virtual environment and install dependencies
3. Dependency Security Scan - Scan for vulnerable dependencies using Safety
4. SAST - Static security analysis with Bandit
5. Code Quality & Linting - Enforce code quality standards with Pylint
6. Run Tests with Coverage - Execute pytest with coverage analysis
7. Build Docker Image - Create optimized, secure Docker image
8. Container Security Scan - Scan image for vulnerabilities with Trivy
9. Container Image Verification - Verify the built image works correctly
10. Push to Registry - Publish to Docker Hub
11. Deploy - Deploy container to AWS with security hardening
12. Verify Deployment - Run health checks and verify endpoints
13. Security Compliance Report - Generate comprehensive security report

**- Docker Configuration**

_Multi-Stage Build_

The Dockerfile uses a multi-stage build process:

1. Builder stage: Installs dependencies with build tools
2. Runtime stage: Copies only necessary files for minimal image size

_Security Hardening_

1. Runs as non-root user (appuser)
2. Read-only root filesystem
3. Minimal base image (python:3.11-slim)
4. No unnecessary packages
5. Health checks configured
6. OCI image labels for metadata

_Docker Compose Stack_

1. Flask App: Main application container
2. Nginx: Reverse proxy for production-like setup

**- Project Structure**
```
Flask-CICD-Demo/
├── .idea/                        # IDE configuration
│   ├── .gitignore
│   ├── Flask-CICD-Demo.iml
│   ├── inspectionProfiles/
│   ├── misc.xml
│   ├── modules.xml
│   └── vcs.xml
│
├── jenkins/                      # Jenkins CI/CD server setup
│   ├── Dockerfile                # Custom Jenkins image with tools
│   ├── docker-compose.yml        # Jenkins container configuration
│   ├── plugins.txt               # Jenkins plugins list
│   └── README.md                 # Jenkins setup instructions
│
├── terraform/                    # Infrastructure as Code
│   ├── main.tf                   # Main infrastructure resources
│   ├── variables.tf              # Input variables
│   ├── outputs.tf                # Output values (IPs, DNS)
│   ├── provider.tf               # AWS provider configuration
│   ├── backend.tf                # S3 backend for state management
│   ├── vpc.tf                    # VPC and networking resources
│   ├── security_groups.tf        # Security group rules
│   ├── ec2.tf                    # EC2 instance configuration
│   ├── iam.tf                    # IAM roles and policies
│   ├── terraform.tfvars.example  # Example variable values
│   └── README.md                 # Terraform usage guide
│
├── ansible/                      # Configuration Management
│   ├── inventory/
│   │   ├── hosts.yml             # Inventory file (AWS server IPs)
│   │   └── group_vars/
│   │       └── app_servers.yml   # App server variables
│   ├── roles/
│   │   ├── common/               # Common system setup
│   │   │   ├── tasks/
│   │   │   │   └── main.yml
│   │   │   ├── handlers/
│   │   │   │   └── main.yml
│   │   │   └── templates/
│   │   ├── docker/               # Docker installation
│   │   │   ├── tasks/
│   │   │   │   └── main.yml
│   │   │   └── handlers/
│   │   │       └── main.yml
│   │   ├── security/             # Security hardening
│   │   │   ├── tasks/
│   │   │   │   └── main.yml
│   │   │   └── templates/
│   │   └── flask_app/            # Flask app deployment
│   │       ├── tasks/
│   │       │   └── main.yml
│   │       └── templates/
│   │           └── docker-compose.yml.j2
│   ├── playbooks/
│   │   ├── site.yml              # Main playbook
│   │   ├── app_server.yml        # App server configuration
│   │   └── deploy.yml            # Application deployment
│   ├── ansible.cfg               # Ansible configuration
│   └── README.md                 # Ansible usage guide
│
├── app.py                        # Main Flask application
├── config.py                     # Configuration settings
├── requirements.txt              # Python dependencies
├── test_app.py                   # Test suite
│
├── Dockerfile                    # Multi-stage Docker build (Flask app)
├── docker-compose.yml            # Multi-container setup (Flask + Nginx)
├── nginx.conf                    # Nginx reverse proxy config
│
├── Jenkinsfile                   # CI/CD pipeline definition
├── .gitignore                    # Git ignore rules
└── README.md                     # Project documentation
```

**- Security Best Practices**

_Application Level_

1. Environment-based configuration
2. No hardcoded secrets
3. Input validation on all endpoints

_Container Level_

1. Non-root user execution
2. Read-only filesystem where possible
3. Capability dropping
4. Security options enabled
5. Minimal base images

_Pipeline Level_

1. Dependency vulnerability scanning
2. Static code analysis
3. Container image scanning
4. Automated security reporting
5. Build fails on critical vulnerabilities

**- Testing**

The project includes comprehensive tests covering:

`- Home endpoint functionality
`- Health check endpoint
`- Info endpoint
`- Visit tracking functionality

_Coverage Requirements:_

 - Minimum 80% code coverage enforced in pipeline
 - HTML coverage reports generated
 - Terminal coverage summary displayed

- Infrastructure & Configuration Management

_Terraform_

Infrastructure provisioning will include:

 - AWS EC2 instance for Jenkins
 - VPC and security group configuration
 - S3 bucket for state management
 - IAM roles and policies

_Ansible_

Configuration management will cover:

 - Jenkins installation and configuration
 - Docker setup
 - Security hardening
 - Application deployment automation

**- Monitoring & Logging**

 - Container health checks every 30 seconds
 - Application logs accessible via docker logs
 - Build artifacts archived in Jenkins
 - Security scan reports preserved

**- API Endpoints**

   Endpoint   Method   Description
 - /          GET      Welcome message with visit count
 - /health    GET      Health check status
 - /visits    GET      Recent visits and total count
 - /info      GET      Application metadata

**- Troubleshooting**

Common Issues

 - Container won't start:
    # Check container logs
   docker logs flask-app

    # Check container status
   docker ps -a | grep flask

 - Pipeline fails on security scans:
    - Review the generated reports in Jenkins artifacts
    - Check Safety report for dependency vulnerabilities
    - Check Bandit report for code security issues
    - Check Trivy report for container vulnerabilities
 
 - Tests failing
    # Run tests locally
    source venv/bin/activate
    pytest -v

**- License**

This project is licensed under the MIT License.

👤 Author
Olasehinde Opeyemi

GitLab: @olasehindeo3

Acknowledgments

- Flask documentation
- Docker security best practices
- Jenkins pipeline examples
- DevOps community resources
