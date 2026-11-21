pipeline {
    agent any

    environment {
        IMAGE_NAME = 'share-task-app'
    }

    stages {
        stage('Build image') {
            steps {
                script {
                    env.IMAGE_TAG = "${env.BUILD_NUMBER}"
                    docker.build("${env.IMAGE_NAME}:${env.IMAGE_TAG}")
                }
            }
        }

        stage('Run Django tests') {
            steps {
                sh 'docker run --rm -e USE_SQLITE=1 ${IMAGE_NAME}:${IMAGE_TAG} python manage.py test'
            }
        }

        stage('Deploy to Render') {
            when {
                branch 'main'
            }
            steps {
                withCredentials([string(
                    credentialsId: 'render-deploy-hook',
                    variable: 'RENDER_DEPLOY_HOOK'
                )]) {
                    sh 'curl --fail --silent --show-error --request POST "$RENDER_DEPLOY_HOOK" >/dev/null'
                }
            }
        }
    }

    post {
        always {
            sh 'docker image rm -f ${IMAGE_NAME}:${IMAGE_TAG} || true'
        }
    }
}
