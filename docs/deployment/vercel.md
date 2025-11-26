# Deploying Strix Enhanced to Vercel

Vercel deployment is suitable for the **dashboard and API endpoints**, but has limitations for long-running security scans due to serverless function timeouts.

---

## ⚠️ Important Limitations

| Feature | Vercel Support | Notes |
|---------|----------------|-------|
| Dashboard UI | ✅ Full | Static files served perfectly |
| API Endpoints | ✅ Full | Via serverless functions |
| WebSockets | ⚠️ Limited | Use Vercel's Edge Runtime or external service |
| Long Scans | ❌ Limited | 10s (Hobby) / 60s (Pro) timeout |
| Database | ✅ External | Use Vercel Postgres or Supabase |
| File Storage | ⚠️ Ephemeral | Use S3 or Vercel Blob for persistence |

**Recommendation**: Use Vercel for the dashboard + API, but run actual security scans on a separate service (AWS Lambda, Cloud Run, or dedicated server).

---

## Architecture for Vercel

```
┌─────────────────────────────────────────┐
│         Vercel Edge Network             │
│  (Dashboard + API Serverless Functions) │
└────────────┬────────────────────────────┘
             │
    ┌────────┴────────┐
    │                 │
┌───▼────┐      ┌────▼─────┐
│ Vercel │      │ External │
│Postgres│      │  Redis   │
│        │      │(Upstash) │
└────────┘      └──────────┘
```

---

## Step 1: Install Vercel CLI

```bash
npm install -g vercel
vercel login
```

---

## Step 2: Create Vercel Configuration

Create `vercel.json`:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "strix/interface/dashboard/**",
      "use": "@vercel/static"
    },
    {
      "src": "api/**/*.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/api/(.*)",
      "dest": "/api/$1"
    },
    {
      "src": "/(.*)",
      "dest": "/strix/interface/dashboard/$1"
    }
  ],
  "env": {
    "STRIX_ENV": "production",
    "STRIX_LLM": "@strix_llm",
    "LLM_API_KEY": "@llm_api_key",
    "DATABASE_URL": "@database_url",
    "REDIS_URL": "@redis_url",
    "JWT_SECRET_KEY": "@jwt_secret_key"
  }
}
```

---

## Step 3: Create API Routes for Vercel

Create `api/` directory structure:

```
api/
├── health.py
├── stats.py
├── vulnerabilities.py
├── scans.py
└── poem-templates.py
```

**Example: `api/stats.py`**

```python
from http.server import BaseHTTPRequestHandler
import json

class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        
        stats = {
            'total_vulnerabilities': 5,
            'total_scans': 3,
            'severity_distribution': {
                'critical': 2,
                'high': 1,
                'medium': 2,
                'low': 0,
                'info': 0
            },
            'active_scans': 1
        }
        
        self.wfile.write(json.dumps(stats).encode())
        return
```

---

## Step 4: Set Up Vercel Postgres

```bash
# Install Vercel Postgres
vercel postgres create strix-db

# Get connection string
vercel env pull .env.local
```

Or use **Supabase** (recommended for more features):

```bash
# Sign up at supabase.com
# Create new project
# Get connection string from Settings > Database

# Add to Vercel
vercel env add DATABASE_URL
# Paste: postgresql://postgres:[PASSWORD]@db.[PROJECT].supabase.co:5432/postgres
```

---

## Step 5: Set Up Redis (Upstash)

```bash
# Go to upstash.com
# Create Redis database
# Get connection string

# Add to Vercel
vercel env add REDIS_URL
# Paste: redis://default:[PASSWORD]@[ENDPOINT].upstash.io:6379
```

---

## Step 6: Configure Environment Variables

```bash
# Add secrets to Vercel
vercel env add STRIX_LLM
# Enter: openai/gpt-5

vercel env add LLM_API_KEY
# Enter: your-openai-api-key

vercel env add JWT_SECRET_KEY
# Enter: your-jwt-secret-key

vercel env add SECRET_KEY
# Enter: your-app-secret-key
```

---

## Step 7: Create `requirements.txt` for Vercel

```txt
fastapi==0.104.1
uvicorn==0.24.0
pydantic==2.5.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
psycopg2-binary==2.9.9
redis==5.0.1
```

---

## Step 8: Deploy to Vercel

```bash
# From project root
cd strix-enhanced

# Deploy
vercel

# Follow prompts:
# - Link to existing project? No
# - Project name: strix-enhanced
# - Directory: ./
# - Override settings? No

# Production deployment
vercel --prod
```

---

## Step 9: Configure Custom Domain (Optional)

```bash
# Add domain
vercel domains add your-domain.com

# Configure DNS
# Add CNAME record: your-domain.com -> cname.vercel-dns.com
```

---

## Alternative: Hybrid Deployment

For best results, use a **hybrid approach**:

### Option A: Vercel Dashboard + AWS Lambda Scans

```
┌──────────────┐         ┌─────────────┐
│   Vercel     │────────▶│ AWS Lambda  │
│  Dashboard   │  Trigger│   Scanner   │
│   + API      │  Scan   │  (Python)   │
└──────────────┘         └─────────────┘
```

**Benefits:**
- Fast, global dashboard on Vercel
- No timeout limits for scans on Lambda
- Cost-effective

### Option B: Vercel Dashboard + Cloud Run Backend

```
┌──────────────┐         ┌─────────────┐
│   Vercel     │────────▶│  GCP Cloud  │
│  Dashboard   │  API    │    Run      │
│  (Frontend)  │  Calls  │  (Backend)  │
└──────────────┘         └─────────────┘
```

**Benefits:**
- Vercel handles CDN and static files
- Cloud Run handles long-running scans
- WebSocket support on Cloud Run

---

## Simplified Vercel-Only Deployment

If you want **Vercel-only** (accepting limitations):

1. **Dashboard works perfectly** ✅
2. **API endpoints work** ✅
3. **Scans must be < 60 seconds** ⚠️
4. **Use external queue** for long scans (e.g., Vercel Cron + Queue)

**Modified Architecture:**

```python
# api/scan.py - Queue scan instead of running it
from http.server import BaseHTTPRequestHandler
import json

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        # Instead of running scan, add to queue
        # Return immediately with scan ID
        scan_id = "scan_123"
        
        # Add to queue (Redis, SQS, etc.)
        # Actual scan runs on separate worker
        
        self.send_response(202)  # Accepted
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        
        response = {
            'scan_id': scan_id,
            'status': 'queued',
            'message': 'Scan queued for processing'
        }
        
        self.wfile.write(json.dumps(response).encode())
```

---

## Cost Comparison

| Service | Vercel | AWS (ECS) | GCP (Cloud Run) |
|---------|--------|-----------|-----------------|
| **Hobby/Free** | $0 (100GB bandwidth) | N/A | $0 (2M requests) |
| **Pro** | $20/month | ~$86/month | ~$30/month |
| **Bandwidth** | Included | $0.09/GB | $0.12/GB |
| **Best For** | Dashboard only | Full platform | Balanced |

---

## Deployment Commands

```bash
# Development
vercel dev

# Preview deployment
vercel

# Production deployment
vercel --prod

# View logs
vercel logs

# Check deployment status
vercel inspect [deployment-url]
```

---

## Monitoring on Vercel

- **Analytics**: Built-in at vercel.com/dashboard
- **Logs**: Real-time via `vercel logs`
- **Errors**: Automatic error tracking
- **Performance**: Web Vitals monitoring

---

## Recommended Setup

**For Production:**
1. **Vercel**: Dashboard + lightweight API
2. **Cloud Run/Lambda**: Heavy scanning workloads
3. **Supabase**: PostgreSQL database
4. **Upstash**: Redis cache

**For Demo/Testing:**
1. **Vercel**: Everything (with timeout awareness)
2. **Vercel Postgres**: Database
3. **Upstash**: Redis

---

## Next Steps

1. Create API routes in `api/` directory
2. Test locally with `vercel dev`
3. Deploy to preview: `vercel`
4. Deploy to production: `vercel --prod`
5. Monitor at vercel.com/dashboard

---

## Troubleshooting

**Timeout errors:**
- Reduce scan scope
- Use async/queue pattern
- Consider hybrid deployment

**Database connection issues:**
- Check connection pooling
- Use Supabase connection pooler
- Verify environment variables

**Build failures:**
- Check `requirements.txt`
- Verify Python version (3.9-3.11 supported)
- Review build logs

Would you like me to create the Vercel API routes and configuration files?
