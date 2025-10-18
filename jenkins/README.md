This directory contains the Docker configuration for running Jenkins with all required tools for the Flask CI/CD pipeline.

## Quick Start
docker-compose up -d

# Get initial admin password
docker exec jenkins cat /var/jenkins_home/secrets/initialAdminPassword

# Access Jenkins
open http://localhost:8080

## Installed Tools

### System Tools
- Python 3.11
- Docker & Docker Compose
- Git
- Trivy (container security scanner)
- Terraform (infrastructure provisioning)
- Ansible (configuration management)
- AWS CLI

### Python Tools (installed in pipeline)
- Safety, Bandit, Pylint
- pytest, coverage

## Jenkins Configuration

1. Access Jenkins at `http://localhost:8080`
2. Use the initial admin password from above
3. Install suggested plugins (or use pre-installed from plugins.txt)
4. Create first admin user
5. Configure Docker Hub credentials (ID: `dockerhub-credentials`)
6. Configure Git credentials (ID: `gitlab-creds`)
7. Configure AWS credentials
8. Create pipeline job pointing to `../Jenkinsfile`

## Maintenance
# View logs
docker logs -f jenkins

# Restart Jenkins
docker-compose restart

# Stop Jenkins
docker-compose down

# Stop and remove volumes (clean slate)
docker-compose down -v

# Update Jenkins
docker-compose pull
docker-compose up -d

## Troubleshooting

### Docker permission issues
docker exec -it jenkins bash
chmod 666 /var/run/docker.sock

### Pipeline can't find tools
# Verify tools are installed
docker exec jenkins trivy --version
docker exec jenkins terraform --version
docker exec jenkins ansible --version

