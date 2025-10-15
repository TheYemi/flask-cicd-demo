pipeline {
    agent any
    
    environment {
        DOCKER_IMAGE = "theyemiii/flask-cicd-app"
        DOCKER_TAG = "${BUILD_NUMBER}"
        DOCKER_REGISTRY = "docker.io"
        DOCKER_CREDENTIALS_ID = "dockerhub-credentials"
        
        TRIVY_VERSION = "0.48.0"
        SAFETY_CHECK = "true"
        
        COVERAGE_THRESHOLD = "80"
        
        SLACK_CHANNEL = "#cicd-alerts"
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo "code checked out successfully"
                script {
                    // to capture git commit info for tracking
                    env.GIT_COMMIT_MSG = sh(script: 'git log -1 --pretty=%B', returnStdout: true).trim()
                    env.GIT_AUTHOR = sh(script: 'git log -1 --pretty=%an', returnStdout: true).trim()
                }
            }
        }
        
        stage('Secret Scanning') {
            steps {
                echo "scanning for secrets and credentials..."
                script {
                    sh '''
                        # installing trufflehog 
                        if ! command -v trufflehog &> /dev/null; then
                            echo "Installing trufflehog..."
                            wget -q https://github.com/trufflesecurity/trufflehog/releases/download/v3.63.2/trufflehog_3.63.2_linux_amd64.tar.gz
                            tar -xzf trufflehog_3.63.2_linux_amd64.tar.gz
                            chmod +x trufflehog
                            sudo mv trufflehog /usr/local/bin/ || mv trufflehog ~/bin/
                        fi
                        
                        # scanning for secrets
                        echo "Scanning repository for exposed secrets..."
                        trufflehog filesystem . --json --no-update > trufflehog-report.json || true
                        
                        # checking if any secrets were found
                        if [ -s trufflehog-report.json ] && [ "$(cat trufflehog-report.json)" != "" ]; then
                            echo "WARNING: Potential secrets detected!"
                            cat trufflehog-report.json
                            exit 1
                        else
                            echo "no secrets were detected"
                        fi
                    '''
                }
            }
        }
        
        stage('Setup Python Environment') {
            steps {
                echo "setting up Python virtual environment and installing dependencies..."
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt
                    # install additional dev dependencies for security and quality checks
                    pip install safety bandit pylint pytest-cov
                '''
            }
        }
        
        stage('Dependency Security Scan') {
            steps {
                echo "running tests and scanning dependencies for known vulnerabilities..."
                sh '''
                    . venv/bin/activate

                    echo "running Safety check..."
                    safety check --json --output safety-report.json || true
                    safety check || true
                    
                    if [ -f safety-report.json ]; then
                        echo "safety check results:"
                        cat safety-report.json
                    fi
                '''
            }
        }
        
        stage('SAST - Static Application Security Testing') {
            steps {
                echo "running static security analysis with Bandit..."
                sh '''
                    . venv/bin/activate
                    
                    echo "Running Bandit security scan..."
                    bandit -r . -f json -o bandit-report.json || true
                    bandit -r . -f txt || true
                    
                    if [ -f bandit-report.json ]; then
                        HIGH_ISSUES=$(cat bandit-report.json | python3 -c "import sys, json; data=json.load(sys.stdin); print(len([x for x in data.get('results', []) if x.get('issue_severity') == 'HIGH']))" 2>/dev/null || echo "0")
                        if [ "$HIGH_ISSUES" -gt "0" ]; then
                            echo "found $HIGH_ISSUES high-severity security issues!"
                            echo "review bandit-report.json for details"
                        fi
                    fi
                '''
            }
        }

        stage('Code Quality & Linting') {
            steps {
                echo "running code quality checks..."
                sh '''
                    . venv/bin/activate
                    
                    echo "Running Pylint..."
                    pylint app.py --exit-zero --output-format=json > pylint-report.json || true
                    pylint app.py --exit-zero || true

                    if [ -f pylint-report.json ]; then
                        echo "code quality score:"
                        python3 -c "import json; data=json.load(open('pylint-report.json')); print(f'Score: {data[0].get(\"score\", \"N/A\")}/10')" 2>/dev/null || echo "Score available in report"
                    fi
                '''
            }
        }
        
        stage('Run Tests with Coverage') {
            steps {
                echo "running tests with coverage analysis..."
                sh '''
                    . venv/bin/activate
                    
                    pytest -v --cov=. --cov-report=xml --cov-report=html --cov-report=term
                    
                    COVERAGE=$(coverage report | grep TOTAL | awk '{print $4}' | sed 's/%//')
                    echo "code coverage: $COVERAGE%"
                    
                    if [ $(echo "$COVERAGE < $COVERAGE_THRESHOLD" | bc) -eq 1 ]; then
                        echo "Warning: coverage $COVERAGE% is below threshold $COVERAGE_THRESHOLD%"
                    else
                        echo "coverage meets threshold"
                    fi
                '''
            }
        }

         stage('Build Docker Image') {
            steps {
                script {
                    echo "building docker image: ${DOCKER_IMAGE}:${DOCKER_TAG}"
                    sh """
                        docker build \
                            --build-arg BUILD_DATE=\$(date -u +'%Y-%m-%dT%H:%M:%SZ') \
                            --build-arg VCS_REF=\$(git rev-parse --short HEAD) \
                            --build-arg VERSION=${DOCKER_TAG} \
                            -t ${DOCKER_IMAGE}:${DOCKER_TAG} \
                            -t ${DOCKER_IMAGE}:latest .
                    """
                    echo "docker image built successfully"
                }
            }
        }
        
        stage('container Security Scan - Trivy') {
            steps {
                echo "scanning Docker image for vulnerabilities with Trivy..."
                script {
                    sh '''
                        if ! command -v trivy &> /dev/null; then
                            echo "Installing Trivy..."
                            wget -qO - https://aquasecurity.github.io/trivy-repo/deb/public.key | sudo apt-key add -
                            echo "deb https://aquasecurity.github.io/trivy-repo/deb $(lsb_release -sc) main" | sudo tee -a /etc/apt/sources.list.d/trivy.list
                            sudo apt-get update
                            sudo apt-get install trivy -y
                        fi
                        
                        echo "Scanning ${DOCKER_IMAGE}:${DOCKER_TAG}..."
                        trivy image --severity HIGH,CRITICAL --format json --output trivy-report.json ${DOCKER_IMAGE}:${DOCKER_TAG}
                        trivy image --severity HIGH,CRITICAL ${DOCKER_IMAGE}:${DOCKER_TAG}
                        
                        CRITICAL=$(cat trivy-report.json | grep -o '"Severity":"CRITICAL"' | wc -l)
                        HIGH=$(cat trivy-report.json | grep -o '"Severity":"HIGH"' | wc -l)
                        
                        echo "found $CRITICAL CRITICAL and $HIGH HIGH vulnerabilities"
                        
                        if [ "$CRITICAL" -gt "2" ]; then
                            echo "too many critical vulnerabilities found!"
                            echo "please review and fix before proceeding"
                            exit 1
                        fi
                    '''
                }
            }
        }

        stage('Container Image Verification') {
            steps {
                echo "verifying Docker image..."
                sh '''
                    docker run --rm ${DOCKER_IMAGE}:${DOCKER_TAG} python -c "import app; print('image verification successful')"
                    
                    SIZE=$(docker images ${DOCKER_IMAGE}:${DOCKER_TAG} --format "{{.Size}}")
                    echo "Image size: $SIZE"
                '''
            }
        }

        stage('Push to Registry') {
            steps {
                script {
                    echo "pushing images to DockerHub..."
                    withCredentials([usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS'
                    )]) {
                        sh '''
                            echo $DOCKER_PASS | docker login -u $DOCKER_USER --password-stdin
                            docker push ${DOCKER_IMAGE}:${DOCKER_TAG}
                            docker push ${DOCKER_IMAGE}:latest
                            docker logout
                        '''
                    }
                    echo 'docker images pushed successfully!'
                }
            }
        }

        stage('Deploy') {
            steps {
                script {
                    echo "deploying Flask app..."
                    sh '''
                        docker stop flask-app || true
                        docker rm flask-app || true

                        docker run -d \
                            -p 5000:5000 \
                            --name flask-app \
                            --restart unless-stopped \
                            --read-only \
                            --tmpfs /tmp \
                            --security-opt no-new-privileges:true \
                            --cap-drop ALL \
                            --cap-add NET_BIND_SERVICE \
                            ${DOCKER_IMAGE}:latest
                        
                        echo "waiting for container to start..."
                        sleep 7
                        
                        echo "container status:"
                        docker ps -a | grep flask-app
                        
                        echo "container logs:"
                        docker logs flask-app
                    '''
                    echo "deployment complete, app running at http://localhost:5000"
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                echo "verifying app deployment..."
                sh '''
                    docker ps | grep flask-app
                    
                    echo "Running health check..."
                    for i in {1..5}; do
                        if curl -f http://localhost:5000/health; then
                            echo "health check passed!"
                            break
                        else
                            echo "attempt $i failed, retrying..."
                            sleep 2
                        fi
                    done
                    
                    echo "testing endpoint..."
                    curl -s http://localhost:5000/ | python3 -m json.tool
                '''
            }
        }

        stage('Security Compliance Report') {
            steps {
                echo "generating security compliance report..."
                script {
                    sh '''
                        cat > security-report.txt << EOF
========================================================================================
SECURITY SCAN SUMMARY - Build #${BUILD_NUMBER}
========================================================================================
Build Date: $(date)
Git Commit: $(git rev-parse --short HEAD)
Git Author: ${GIT_AUTHOR}
Commit Message: ${GIT_COMMIT_MSG}

--- SECRET SCANNING ---
Tool: TruffleHog
Status: $([ -s trufflehog-report.json ] && echo "secrets Found" || echo "clean")

--- DEPENDENCY SCANNING ---
Tool: Safety
Status: $([ -f safety-report.json ] && echo "completed" || echo "no report")

--- SAST SCANNING ---
Tool: Bandit
Status: $([ -f bandit-report.json ] && echo "completed" || echo "no report")

--- CONTAINER SCANNING ---
Tool: Trivy
Status: $([ -f trivy-report.json ] && echo "completed" || echo "no report")

--- CODE COVERAGE ---
Status: $(coverage report 2>/dev/null | grep TOTAL | awk '{print $4}' || echo "N/A")

========================================================================================
EOF
                        cat security-report.txt
                    '''
                }
            }
        }
    }

         post {
        always {
            echo "cleaning up..."
            archiveArtifacts artifacts: '*-report.*', allowEmptyArchive: true, fingerprint: true

            sh '''
                docker system prune -f || true

                docker images ${DOCKER_IMAGE} --format "{{.Tag}}" | tail -n +6 | xargs -I {} docker rmi ${DOCKER_IMAGE}:{} 2>/dev/null || true
            '''
            
            echo "pipeline completed"
        }
        
        success {
            echo 'pipeline SUCCEEDED!'
            echo "ppp deployed at http://localhost:5000"
            echo "build #${BUILD_NUMBER} completed successfully"
        }
        
        failure {
            echo 'pipeline FAILED!'
            echo 'check logs above for errors'
            echo "build #${BUILD_NUMBER} failed"
            "
        }
        
        unstable {
            echo 'pipeline UNSTABLE, some tests or checks failed'
        }
    }
}


