@Library('my-shared-lib') _   

pipeline {
    agent any

    tools {
        jdk 'jdk21' 
    }

    parameters {
        string(name: 'APP_SERVICE', defaultValue: 'PAYMENTS')
        string(name: 'MICROSERVICE', defaultValue: 'payment-service')
        choice(name: 'ENVIRONMENT', choices: ['dev', 'qa', 'uat', 'prod'])
        
        // CREATE_INFRA 
        choice(name: 'DEPLOYMENT_ACTION', choices: ['BUILD', 'DEPLOY', 'RESTART', 'ROLLBACK', 'CREATE_INFRA'])
        
        choice(name: 'INFRA_TOOL', choices: ['TERRAFORM', 'ANSIBLE'])
        
        // repo name parameters
        string(name: 'REPO_NAME', defaultValue: 'my-infra-repo', description: 'Enter GitLab Repo Name')
    }

    environment {
        AWS_REGION = 'eu-north-1'
        AWS_ACCOUNT_ID = 'YOUR_AWS_ACCOUNT_ID' 
        ECR_REGISTRY = "${AWS_ACCOUNT_ID}.dkr.ecr.${AWS_REGION}.amazonaws.com"
        ECR_REPO = "${ECR_REGISTRY}/${params.MICROSERVICE}"
        IMAGE_TAG = "${env.BUILD_NUMBER}"
    }

    stages {
        stage('Validate') {
            steps {
                script {
                    if (!params.MICROSERVICE?.trim()) {
                        error('Microservice is required')
                    }
                    echo "Selected: ${params.MICROSERVICE} in ${params.ENVIRONMENT} for ${params.DEPLOYMENT_ACTION}"
                }
            }
        }

        // =========================================================
        // Crete repo in gitlab
        // =========================================================
        stage('Create Infra Repo') {
            when { expression { params.DEPLOYMENT_ACTION == 'CREATE_INFRA' } }
            steps {
                script {
                    echo "Creating ${params.INFRA_TOOL} repo named ${params.REPO_NAME}..."
                    // gitlab-token हे Jenkins Credentials मधून घेतले जाईल
                    withCredentials([string(credentialsId: 'gitlab-token', variable: 'GITLAB_TOKEN')]) {
                        sh """
                            python3 scripts/create_infra_repo.py ${params.INFRA_TOOL} ${params.REPO_NAME} ${params.MICROSERVICE}
                        """
                    }
                }
            }
        }

        // =========================================================
        // BUILD and DEPLOY 
        // =========================================================
        stage('Production Approval') {
            when { expression { params.ENVIRONMENT == 'prod' && params.DEPLOYMENT_ACTION != 'BUILD' && params.DEPLOYMENT_ACTION != 'CREATE_INFRA' } }
            steps {
                input message: "Approve ${params.DEPLOYMENT_ACTION} for PROD?", ok: 'Approve'
            }
        }

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Build & Test') {
            when { expression { params.DEPLOYMENT_ACTION == 'BUILD' || params.DEPLOYMENT_ACTION == 'DEPLOY' } }
            steps {
                script {
                    buildApp(params.MICROSERVICE) 
                }
            }
        }

        stage('Docker Push') {
            when { expression { params.DEPLOYMENT_ACTION == 'DEPLOY' } }
            steps {
                script {
                    dockerBuild(params.MICROSERVICE, env.ECR_REPO, env.IMAGE_TAG, env.AWS_REGION)
                }
            }
        }

        stage('Deploy / Operate') {
            when { expression { params.DEPLOYMENT_ACTION != 'BUILD' && params.DEPLOYMENT_ACTION != 'CREATE_INFRA' } }
            steps {
                script {
                    deployToEks(params.MICROSERVICE, params.DEPLOYMENT_ACTION, params.ENVIRONMENT, env.ECR_REPO, env.IMAGE_TAG, env.AWS_REGION)
                }
            }
        }
    }

    post {
        success { echo 'Pipeline completed successfully.' }
        failure { echo 'Pipeline failed. Review Console Output.' }
        always  { echo "Result: ${currentBuild.currentResult}" }
    }
}
