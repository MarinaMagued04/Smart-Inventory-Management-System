pipeline {
    agent any

    options {
        timeout(time: 20, unit: 'MINUTES')
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        TAG = "${env.BUILD_NUMBER}"
        NET = "ci-${env.BUILD_NUMBER}"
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
