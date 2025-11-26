# Deploying Strix Enhanced to AWS

This guide covers deploying Strix Enhanced to AWS using ECS Fargate, RDS PostgreSQL, and ElastiCache Redis.

---

## Prerequisites

- AWS CLI installed and configured
- Docker installed locally
- AWS account with appropriate permissions
- Domain name (optional, for custom domain)

---

## Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Application Load Balancer            │
│                  (HTTPS/SSL Termination)                │
└────────────────────┬────────────────────────────────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
    ┌────▼────┐            ┌────▼────┐
    │  ECS    │            │  ECS    │
    │ Task 1  │            │ Task 2  │
    └────┬────┘            └────┬────┘
         │                       │
         └───────────┬───────────┘
                     │
         ┌───────────┴───────────┐
         │                       │
    ┌────▼────┐            ┌────▼────┐
    │   RDS   │            │ ElastiCache│
    │PostgreSQL│            │   Redis   │
    └─────────┘            └───────────┘
```

---

## Step 1: Create RDS PostgreSQL Database

```bash
# Create DB subnet group
aws rds create-db-subnet-group \
  --db-subnet-group-name strix-db-subnet \
  --db-subnet-group-description "Strix DB Subnet Group" \
  --subnet-ids subnet-xxx subnet-yyy

# Create security group for RDS
aws ec2 create-security-group \
  --group-name strix-rds-sg \
  --description "Security group for Strix RDS" \
  --vpc-id vpc-xxx

# Allow PostgreSQL access from ECS tasks
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxx \
  --protocol tcp \
  --port 5432 \
  --source-group sg-yyy  # ECS security group

# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier strix-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 15.4 \
  --master-username strix \
  --master-user-password YOUR_SECURE_PASSWORD \
  --allocated-storage 20 \
  --db-subnet-group-name strix-db-subnet \
  --vpc-security-group-ids sg-xxx \
  --backup-retention-period 7 \
  --no-publicly-accessible
```

---

## Step 2: Create ElastiCache Redis

```bash
# Create cache subnet group
aws elasticache create-cache-subnet-group \
  --cache-subnet-group-name strix-redis-subnet \
  --cache-subnet-group-description "Strix Redis Subnet Group" \
  --subnet-ids subnet-xxx subnet-yyy

# Create security group for Redis
aws ec2 create-security-group \
  --group-name strix-redis-sg \
  --description "Security group for Strix Redis" \
  --vpc-id vpc-xxx

# Allow Redis access from ECS tasks
aws ec2 authorize-security-group-ingress \
  --group-id sg-xxx \
  --protocol tcp \
  --port 6379 \
  --source-group sg-yyy  # ECS security group

# Create Redis cluster
aws elasticache create-cache-cluster \
  --cache-cluster-id strix-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1 \
  --cache-subnet-group-name strix-redis-subnet \
  --security-group-ids sg-xxx
```

---

## Step 3: Create ECR Repository and Push Image

```bash
# Create ECR repository
aws ecr create-repository --repository-name strix-enhanced

# Get login credentials
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

# Build and tag image
docker build -t strix-enhanced .
docker tag strix-enhanced:latest YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/strix-enhanced:latest

# Push to ECR
docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/strix-enhanced:latest
```

---

## Step 4: Store Secrets in AWS Secrets Manager

```bash
# Create secret for database password
aws secretsmanager create-secret \
  --name strix/db-password \
  --secret-string "YOUR_SECURE_DB_PASSWORD"

# Create secret for JWT key
aws secretsmanager create-secret \
  --name strix/jwt-secret \
  --secret-string "YOUR_JWT_SECRET_KEY"

# Create secret for LLM API key
aws secretsmanager create-secret \
  --name strix/llm-api-key \
  --secret-string "YOUR_OPENAI_API_KEY"
```

---

## Step 5: Create ECS Cluster and Task Definition

**Create `task-definition.json`:**

```json
{
  "family": "strix-enhanced",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::YOUR_ACCOUNT_ID:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::YOUR_ACCOUNT_ID:role/strixTaskRole",
  "containerDefinitions": [
    {
      "name": "strix-api",
      "image": "YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/strix-enhanced:latest",
      "portMappings": [
        {
          "containerPort": 8080,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "STRIX_ENV",
          "value": "production"
        },
        {
          "name": "DATABASE_URL",
          "value": "postgresql://strix:PASSWORD@RDS_ENDPOINT:5432/strix"
        },
        {
          "name": "REDIS_URL",
          "value": "redis://REDIS_ENDPOINT:6379"
        },
        {
          "name": "STRIX_LLM",
          "value": "openai/gpt-5"
        }
      ],
      "secrets": [
        {
          "name": "DB_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:strix/db-password"
        },
        {
          "name": "JWT_SECRET_KEY",
          "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:strix/jwt-secret"
        },
        {
          "name": "LLM_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:strix/llm-api-key"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/strix-enhanced",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "curl -f http://localhost:8080/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

**Register task definition:**

```bash
aws ecs register-task-definition --cli-input-json file://task-definition.json
```

---

## Step 6: Create Application Load Balancer

```bash
# Create ALB
aws elbv2 create-load-balancer \
  --name strix-alb \
  --subnets subnet-xxx subnet-yyy \
  --security-groups sg-xxx \
  --scheme internet-facing \
  --type application

# Create target group
aws elbv2 create-target-group \
  --name strix-tg \
  --protocol HTTP \
  --port 8080 \
  --vpc-id vpc-xxx \
  --target-type ip \
  --health-check-path /health \
  --health-check-interval-seconds 30

# Create HTTPS listener (requires SSL certificate)
aws elbv2 create-listener \
  --load-balancer-arn arn:aws:elasticloadbalancing:... \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=arn:aws:acm:... \
  --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:...
```

---

## Step 7: Create ECS Service

```bash
# Create ECS cluster
aws ecs create-cluster --cluster-name strix-cluster

# Create ECS service
aws ecs create-service \
  --cluster strix-cluster \
  --service-name strix-service \
  --task-definition strix-enhanced \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=DISABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=strix-api,containerPort=8080"
```

---

## Step 8: Configure Auto Scaling

```bash
# Register scalable target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/strix-cluster/strix-service \
  --min-capacity 2 \
  --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/strix-cluster/strix-service \
  --policy-name strix-cpu-scaling \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration file://scaling-policy.json
```

**scaling-policy.json:**
```json
{
  "TargetValue": 70.0,
  "PredefinedMetricSpecification": {
    "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
  },
  "ScaleInCooldown": 300,
  "ScaleOutCooldown": 60
}
```

---

## Step 9: Set Up CloudWatch Monitoring

```bash
# Create CloudWatch dashboard
aws cloudwatch put-dashboard \
  --dashboard-name Strix-Enhanced \
  --dashboard-body file://dashboard.json

# Create alarms
aws cloudwatch put-metric-alarm \
  --alarm-name strix-high-cpu \
  --alarm-description "Alert when CPU exceeds 80%" \
  --metric-name CPUUtilization \
  --namespace AWS/ECS \
  --statistic Average \
  --period 300 \
  --threshold 80 \
  --comparison-operator GreaterThanThreshold \
  --evaluation-periods 2
```

---

## Estimated Monthly Costs

| Service | Configuration | Estimated Cost |
|---------|--------------|----------------|
| ECS Fargate (2 tasks) | 0.5 vCPU, 1GB RAM | ~$30/month |
| RDS PostgreSQL | db.t3.micro | ~$15/month |
| ElastiCache Redis | cache.t3.micro | ~$12/month |
| Application Load Balancer | - | ~$20/month |
| Data Transfer | 100GB/month | ~$9/month |
| **Total** | | **~$86/month** |

---

## Maintenance

### Update Deployment

```bash
# Build and push new image
docker build -t strix-enhanced .
docker tag strix-enhanced:latest YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/strix-enhanced:latest
docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/strix-enhanced:latest

# Force new deployment
aws ecs update-service \
  --cluster strix-cluster \
  --service strix-service \
  --force-new-deployment
```

### View Logs

```bash
# Stream logs
aws logs tail /ecs/strix-enhanced --follow
```

### Scale Service

```bash
# Scale to 5 tasks
aws ecs update-service \
  --cluster strix-cluster \
  --service strix-service \
  --desired-count 5
```

---

## Troubleshooting

**Service won't start:**
- Check CloudWatch logs: `/ecs/strix-enhanced`
- Verify security groups allow traffic
- Ensure secrets are accessible

**Database connection issues:**
- Verify RDS endpoint in environment variables
- Check security group rules
- Test connection from ECS task

**High costs:**
- Review CloudWatch metrics for unused resources
- Consider Reserved Instances for predictable workloads
- Enable auto-scaling to reduce idle capacity

---

## Next Steps

- Set up CI/CD with AWS CodePipeline
- Configure Route 53 for custom domain
- Enable AWS WAF for additional security
- Set up backup automation with AWS Backup
