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
        
        PATH = "/var/jenkins_home/bin:$PATH"
    }
    
    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo "code checked out successfully"
                script {
                    env.GIT_COMMIT_MSG = sh(script: 'git log -1 --pretty=%B', returnStdout: true).trim()
                    env.GIT_AUTHOR = sh(script: 'git log -1 --pretty=%an', returnStdout: true).trim()
                }
            }
        }
        
        stage('Setup Python Environment') {
            steps {
                echo "resetting Python environment..."
                sh '''
                    echo "cleaning workspace..."
                    
                    rm -rf venv
                    find . -type d -name "__pycache__" -exec rm -rf {} +
                    find . -type f -name "*.pyc" -delete

                    echo "setting up Python virtual environment and installing dependencies..."
                
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip
                    pip install -r requirements.txt 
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
                    
                    safety check --json > safety-report.json || true
                    VULNS=$(grep -o '"vulnerability_id":' safety-report.json | wc -l)
                    echo "Vulnerabilities found: $VULNS"

                    if [ "$VULNS" -gt 0 ]; then
                        echo "Dependency vulnerabilities detected!"
                        echo "See safety-report.json for details."
                        exit 1
                    fi
                '''
            }
        }
        
        stage('SAST') {
            steps {
                echo "running static security analysis with Bandit..."
                sh '''
                    . venv/bin/activate
                    
                    echo "running Bandit security scan..."
                    bandit -r . -x ./venv,./tests -f json > bandit-report.json 2>&1 || true
                    bandit -r . -x ./venv,./tests -f txt -q || true
                    
                    if [ -f bandit-report.json ]; then
                        HIGH_ISSUES=$(cat bandit-report.json | python3 -c "import sys, json; data=json.load(sys.stdin); print(len([x for x in data.get('results', []) if x.get('issue_severity') == 'HIGH']))" || echo 0)
                        echo "High-severity issues: $HIGH_ISSUES"
                        if [ "$HIGH_ISSUES" -gt "0" ]; then
                            echo "found $HIGH_ISSUES high-severity security issues!"
                            echo "review bandit-report.json for details"
                        fi
                    else
                        echo "bandit-report.json not created"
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
                    pylint app.py --exit-zero --output-format=json > pylint-report.json 
                    SCORE=$(pylint app.py --score=y | grep "Your code has been rated" | awk '{print $7}' | cut -d'/' -f1)
                    echo "Pylint score: $SCORE"
                    if (( $(echo "$SCORE < 7" | bc -l) )); then
                        echo "Code quality score below threshold (7/10)"
                        exit 1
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

                    echo "waiting for a minute for container to stabilize..."
                    sleep 60

                    echo "finding flask-app container IP..."
                    APP_IP=$(docker inspect -f '{{range.NetworkSettings.Networks}}{{.IPAddress}}{{end}}' flask-app)
                    echo "Container IP: $APP_IP"
                    
                    echo "running health check..."
                    for i in {1..5}; do
                        if curl -f http://$APP_IP:5000/health; then
                            echo "health check passed!"
                            break
                        else
                            echo "attempt $i failed, retrying..."
                            sleep 2
                        fi
                    done
                    
                    echo "testing endpoint..."
                    curl -s http://$APP_IP:5000/ | python3 -m json.tool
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
        }
        
        unstable {
            echo 'pipeline UNSTABLE, some tests or checks failed'
        }
    }
}


