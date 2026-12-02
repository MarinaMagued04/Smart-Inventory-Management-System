pipeline {
    agent any

    options {
        timeout(time: 20, unit: 'MINUTES')
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        TAG    = "${env.BUILD_NUMBER}"
        NET    = "ci-${env.BUILD_NUMBER}"
        REGION = "eu-north-1"
        ECR    = "596440785933.dkr.ecr.eu-north-1.amazonaws.com"
    }

    stages {
        stage('Build images') {
            steps {
                sh 'docker build -t inventory:$TAG ./services/inventory'
                sh 'docker build -t alerts:$TAG ./services/alerts'
                sh 'docker build -t dashboard:$TAG ./dashboard'
            }
        }

        stage('Smoke test') {
            steps {
                sh '''
                    docker network create $NET
                    docker run -d --name db-$TAG --network $NET \
                        -e POSTGRES_USER=inventory -e POSTGRES_PASSWORD=inventory -e POSTGRES_DB=inventory \
                        postgres:16
                    docker run -d --name inv-$TAG --network $NET \
                        -e DB_HOST=db-$TAG inventory:$TAG
                    for i in $(seq 1 30); do
                        if docker run --rm --network $NET curlimages/curl -sf http://inv-$TAG:5000/health; then
                            echo "inventory service is healthy"
                            exit 0
                        fi
                        sleep 3
                    done
                    echo "inventory service did not become healthy"
                    docker logs inv-$TAG
                    exit 1
                '''
            }
        }

        stage('Push to ECR') {
            steps {
                withCredentials([[$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'aws-creds']]) {
                    sh '''
                        aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $ECR
                        for s in inventory alerts dashboard; do
                            docker tag $s:$TAG $ECR/smart-inventory/$s:$TAG
                            docker push $ECR/smart-inventory/$s:$TAG
                        done
                    '''
                }
            }
        }

        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([file(credentialsId: 'k3s-kubeconfig', variable: 'KUBECONFIG'),
                                 [$class: 'AmazonWebServicesCredentialsBinding', credentialsId: 'aws-creds']]) {
                    sh '''
                        kubectl create namespace smart-inventory --dry-run=client -o yaml | kubectl apply -f -
                        kubectl create secret docker-registry ecr-creds -n smart-inventory \
                          --docker-server=$ECR --docker-username=AWS \
                          --docker-password="$(aws ecr get-login-password --region $REGION)" \
                          --dry-run=client -o yaml | kubectl apply -f -
                        kubectl patch serviceaccount default -n smart-inventory \
                          -p '{"imagePullSecrets":[{"name":"ecr-creds"}]}'

                        sed -i "s/ACCOUNT_ID/596440785933/; s/newTag: v1/newTag: $TAG/" k8s-aws/kustomization.yaml
                        kubectl apply -k k8s-aws/
                        kubectl rollout status deployment/inventory -n smart-inventory --timeout=180s
                    '''
                }
            }
        }
    }

    post {
        always {
            sh '''
                docker rm -f inv-$TAG db-$TAG || true
                docker network rm $NET || true
            '''
        }
    }
}
