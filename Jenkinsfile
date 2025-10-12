pipeline {
    agent any

    environment {
        DOCKER_IMAGE = "theyemiii/flask-cicd-app"
        DOCKER_TAG = "${BUILD_NUMBER}"


        DOCKER_REGISTRY = "docker.io"
        DOCKER_CREDENTIALS_ID = "dockerhub-credentials"
    }

    stages {
        stage('Checkout') {
            steps {
                checkout scm
                echo "Code checked out successfully"
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install -r requirements.txt
                '''
            }
        }

        stage('Run Tests') {
            steps {
                sh '''
                    . venv/bin/activate
                    pytest -v
                '''
            }
        }

        stage('Build Docker Image') {
            steps {
                script {
                    echo "Building Docker image: ${DOCKER_IMAGE}:${DOCKER_TAG}"
                    sh "docker build -t ${DOCKER_IMAGE}:${DOCKER_TAG} ."
                    sh "docker tag ${DOCKER_IMAGE}:${DOCKER_TAG} ${DOCKER_IMAGE}:latest"
                    echo "Docker image built successfully"
                }
            }
        }

        stage('Push to Registry') {
            steps {
                script {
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
                    echo 'Docker images pushed successfully!'
                }
            }
        }

        stage('Deploy') {
            steps {
                script {
                    echo "Deploying Flask app..."
                    sh '''
                        docker stop flask-app || true
                        docker rm flask-app || true

                        docker run -d \
                            -p 5000:5000 \
                            --name flask-app \
                            --restart unless-stopped \
                            ${DOCKER_IMAGE}:latest

                        sleep 5

                        echo "Container status:"
                        docker ps -a | grep flask-app

                        echo "Container logs:"
                        docker logs flask-app
                    '''
                    echo "Deployment complete! App running at http://localhost:5000"
                }
            }
        }

        stage('Verify Deployment') {
            steps {
                script {
                    sh '''
                        echo "Testing app health..."
                        curl -f http://localhost:5000 || exit 1
                        echo "App is healthy!"
                    '''
                }
            }
        }
    }

    post {
        always {
            sh 'docker system prune -f || true'
            echo "Pipeline completed"
        }
        success {
            echo 'Pipeline succeeded! App deployed at http://localhost:5000'
        }
        failure {
            echo '❌ Pipeline failed! Check logs above for errors'
            sh 'docker stop flask-app || true'
        }
    }
}