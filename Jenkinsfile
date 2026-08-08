pipeline {
    agent any

    environment {
        AWS_DEFAULT_REGION = 'ap-south-1'
        AWS_ACCOUNT_ID     = '782696281574'
        EKS_CLUSTER_NAME   = 'todolist-cluster'
        AWS_CREDENTIALS_ID = ''
        APP_DOMAIN         = 'share-task.xyz'
        ECR_REPO_NAME      = 'share-task-web'
        IMAGE_TAG          = "${BUILD_NUMBER}"
        ECR_REGISTRY       = "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_DEFAULT_REGION}.amazonaws.com"
        FULL_IMAGE_NAME    = "${ECR_REGISTRY}/${ECR_REPO_NAME}:${IMAGE_TAG}"
    }

    stages {

        stage('Clone Code') {
            steps {
                checkout([
                    $class: 'GitSCM',
                    branches: [[name: '*/main']],
                    userRemoteConfigs: [[
                        url: 'https://github.com/omwarkri/ShareTask-App.git',
                        credentialsId: 'github-cred'
                    ]]
                ])
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                docker build -t $FULL_IMAGE_NAME .
                docker tag $FULL_IMAGE_NAME $ECR_REGISTRY/$ECR_REPO_NAME:latest
                '''
            }
        }

        stage('Push to ECR') {
            steps {
                script {
                    if (env.AWS_CREDENTIALS_ID?.trim()) {
                        withCredentials([
                            usernamePassword(
                                credentialsId: env.AWS_CREDENTIALS_ID,
                                usernameVariable: 'AWS_ACCESS_KEY_ID',
                                passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                            )
                        ]) {
                            sh '''
                            set -e
                            aws sts get-caller-identity
                            aws ecr get-login-password --region $AWS_DEFAULT_REGION | \
                            docker login --username AWS --password-stdin $ECR_REGISTRY
                            docker push $FULL_IMAGE_NAME
                            docker push $ECR_REGISTRY/$ECR_REPO_NAME:latest
                            '''
                        }
                    } else {
                        sh '''
                        set -e
                        aws sts get-caller-identity
                        aws ecr get-login-password --region $AWS_DEFAULT_REGION | \
                        docker login --username AWS --password-stdin $ECR_REGISTRY
                        docker push $FULL_IMAGE_NAME
                        docker push $ECR_REGISTRY/$ECR_REPO_NAME:latest
                        '''
                    }
                }
            }
        }

        stage('Deploy to EKS') {
            steps {
                script {
                    if (env.AWS_CREDENTIALS_ID?.trim()) {
                        withCredentials([
                            usernamePassword(
                                credentialsId: env.AWS_CREDENTIALS_ID,
                                usernameVariable: 'AWS_ACCESS_KEY_ID',
                                passwordVariable: 'AWS_SECRET_ACCESS_KEY'
                            )
                        ]) {
                            sh '''
                            set -e
                            aws sts get-caller-identity
                            aws eks update-kubeconfig --region $AWS_DEFAULT_REGION --name $EKS_CLUSTER_NAME
                            sed -i "s|REPLACE_WITH_WEB_IMAGE:latest|$FULL_IMAGE_NAME|g" k8s/01-deployment.yaml
                            kubectl apply -f k8s/00-namespace-rbac-config.yaml
                            kubectl apply -f k8s/01-deployment.yaml
                            kubectl apply -f k8s/04-service-nodeport.yaml
                            kubectl apply -f k8s/03-ingress.yaml
                            kubectl rollout status deployment/todolist-app -n todolist --timeout=300s
                            kubectl wait --for=condition=Ready certificate/todolist-tls -n todolist --timeout=900s
                            curl --fail --show-error --silent --location --retry 12 --retry-delay 10 https://$APP_DOMAIN/health/live/
                            '''
                        }
                    } else {
                        sh '''
                        set -e
                        aws sts get-caller-identity
                        aws eks update-kubeconfig --region $AWS_DEFAULT_REGION --name $EKS_CLUSTER_NAME
                        sed -i "s|REPLACE_WITH_WEB_IMAGE:latest|$FULL_IMAGE_NAME|g" k8s/01-deployment.yaml
                        kubectl apply -f k8s/00-namespace-rbac-config.yaml
                        kubectl apply -f k8s/01-deployment.yaml
                        kubectl apply -f k8s/04-service-nodeport.yaml
                        kubectl apply -f k8s/03-ingress.yaml
                        kubectl rollout status deployment/todolist-app -n todolist --timeout=300s
                        kubectl wait --for=condition=Ready certificate/todolist-tls -n todolist --timeout=900s
                        curl --fail --show-error --silent --location --retry 12 --retry-delay 10 https://$APP_DOMAIN/health/live/
                        '''
                    }
                }
            }
        }
    }

    post {
        always {
            sh 'docker system prune -f'
        }
        success {
            echo "✅ Deployment Successful 🚀"
                        sh '''
                        set +e
                        INGRESS_HOST=$(kubectl get ingress -n todolist -o jsonpath='{.items[0].spec.rules[0].host}' 2>/dev/null)
                        INGRESS_LB=$(kubectl get svc -n ingress-nginx ingress-nginx-controller -o jsonpath='{.status.loadBalancer.ingress[0].hostname}' 2>/dev/null)
                        NODE_IP=$(kubectl get nodes -o jsonpath='{.items[0].status.addresses[?(@.type=="ExternalIP")].address}' 2>/dev/null)
                        NODE_PORT=$(kubectl get svc -n todolist todolist-service -o jsonpath='{.spec.ports[0].nodePort}' 2>/dev/null)

                        echo "Application links:"
                        if [ -n "$INGRESS_HOST" ]; then
                            echo "- Ingress URL: https://$INGRESS_HOST"
                        fi

                        if [ -n "$INGRESS_LB" ]; then
                            echo "- Configure DNS target: $INGRESS_LB"
                        fi

                        if [ -n "$NODE_IP" ] && [ -n "$NODE_PORT" ]; then
                            echo "- NodePort URL: http://$NODE_IP:$NODE_PORT"
                        fi

                        echo "- ECR latest image: $ECR_REGISTRY/$ECR_REPO_NAME:latest"
                        '''
        }
        failure {
            echo "❌ Deployment Failed"
        }
    }
}