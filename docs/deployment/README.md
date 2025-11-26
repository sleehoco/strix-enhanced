# Strix Enhanced - Cloud Deployment Guide

Quick reference for deploying Strix Enhanced to various cloud platforms.

---

## 🚀 Quick Start

### Vercel (Easiest - Dashboard Only)

```bash
# Install Vercel CLI
npm install -g vercel

# Deploy
cd strix-enhanced
vercel

# Production
vercel --prod
```

**Best for**: Dashboard + lightweight API  
**Limitations**: 60s timeout, no long-running scans  
**Cost**: Free tier available, $20/month Pro  
**Guide**: [docs/deployment/vercel.md](./vercel.md)

---

### AWS ECS Fargate (Full Platform)

```bash
# Build and push Docker image
docker build -t strix-enhanced .
docker tag strix-enhanced:latest YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/strix-enhanced
docker push YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/strix-enhanced

# Deploy with ECS
aws ecs create-service --cluster strix-cluster ...
```

**Best for**: Complete security platform  
**Limitations**: None  
**Cost**: ~$86/month  
**Guide**: [docs/deployment/aws.md](./aws.md)

---

### Docker Compose (Self-Hosted)

```bash
# Copy environment file
cp .env.example .env
# Edit .env with your values

# Start services
docker-compose up -d

# View logs
docker-compose logs -f
```

**Best for**: On-premises deployment  
**Limitations**: You manage infrastructure  
**Cost**: Infrastructure costs only  
**Guide**: See [docker-compose.yml](../../docker-compose.yml)

---

## 📊 Platform Comparison

| Feature | Vercel | AWS ECS | Docker Compose |
|---------|--------|---------|----------------|
| **Setup Time** | 5 min | 30 min | 10 min |
| **Scalability** | Auto | Auto | Manual |
| **Cost (monthly)** | $0-20 | ~$86 | Variable |
| **Long Scans** | ❌ | ✅ | ✅ |
| **WebSockets** | Limited | ✅ | ✅ |
| **Database** | External | RDS | Included |
| **SSL/TLS** | Auto | ALB | Manual |
| **Best For** | Demo/Dashboard | Production | Development |

---

## 🎯 Recommended Deployment Strategy

### For Development/Testing
```
Vercel (Dashboard) + Local Docker (Backend)
```

### For Small Teams
```
Docker Compose on single VPS
+ Managed PostgreSQL (Supabase)
+ Managed Redis (Upstash)
```

### For Production/Enterprise
```
AWS ECS Fargate (Backend)
+ RDS PostgreSQL
+ ElastiCache Redis
+ CloudFront (CDN)
```

### For Hybrid (Best of Both)
```
Vercel (Dashboard - Global CDN)
+ AWS Lambda/Cloud Run (Scans)
+ Managed Database
```

---

## 🔒 Security Checklist

Before deploying to production:

- [ ] Change all default passwords
- [ ] Generate strong `SECRET_KEY` and `JWT_SECRET_KEY`
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS properly
- [ ] Set up rate limiting
- [ ] Enable database backups
- [ ] Configure monitoring/alerts
- [ ] Review security headers
- [ ] Restrict database access
- [ ] Use secrets manager for API keys

---

## 📚 Detailed Guides

- **Vercel**: [docs/deployment/vercel.md](./vercel.md)
- **AWS**: [docs/deployment/aws.md](./aws.md)
- **GCP**: Coming soon
- **Azure**: Coming soon
- **Self-Hosted**: Coming soon

---

## 🆘 Quick Troubleshooting

**Deployment fails:**
- Check environment variables
- Verify Docker image builds locally
- Review deployment logs

**Database connection errors:**
- Verify `DATABASE_URL` format
- Check security group/firewall rules
- Test connection from deployment environment

**API timeouts:**
- Increase function timeout (if supported)
- Consider async/queue pattern
- Use hybrid deployment for long scans

---

## 💰 Cost Estimates

### Minimal (Vercel + Managed Services)
- Vercel: $0-20/month
- Supabase: $0-25/month
- Upstash Redis: $0-10/month
- **Total: $0-55/month**

### Standard (AWS ECS)
- ECS Fargate: ~$30/month
- RDS PostgreSQL: ~$15/month
- ElastiCache: ~$12/month
- Load Balancer: ~$20/month
- **Total: ~$86/month**

### Enterprise (Multi-region)
- Multiple ECS clusters
- Multi-AZ database
- CloudFront CDN
- **Total: $300+/month**

---

## 🚀 Next Steps

1. Choose your deployment platform
2. Follow the specific guide
3. Configure environment variables
4. Deploy and test
5. Set up monitoring
6. Configure custom domain (optional)
7. Enable auto-scaling (if supported)
