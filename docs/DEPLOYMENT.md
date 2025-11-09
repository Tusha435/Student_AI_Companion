# Deployment Guide

This guide covers deploying the Student AI Companion to production.

## Prerequisites

- Python 3.10+
- Node.js 18+
- PostgreSQL (optional, for production scale)
- Redis (optional, for caching)
- NGINX (for reverse proxy)
- SSL certificate (Let's Encrypt recommended)

## Production Deployment

### 1. Backend Deployment

#### Option A: Traditional Server (Ubuntu/Debian)

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python 3.10+
sudo apt install python3.10 python3.10-venv python3-pip -y

# Create application user
sudo useradd -m -s /bin/bash studentai
sudo su - studentai

# Clone repository
git clone <your-repo-url> Student_AI_Companion
cd Student_AI_Companion/backend

# Create virtual environment
python3.10 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up environment
cp .env.example .env
nano .env  # Configure production settings

# Create systemd service
sudo nano /etc/systemd/system/studentai.service
```

**systemd service file:**
```ini
[Unit]
Description=Student AI Companion Backend
After=network.target

[Service]
User=studentai
Group=studentai
WorkingDirectory=/home/studentai/Student_AI_Companion/backend
Environment="PATH=/home/studentai/Student_AI_Companion/backend/venv/bin"
ExecStart=/home/studentai/Student_AI_Companion/backend/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl enable studentai
sudo systemctl start studentai
sudo systemctl status studentai
```

#### Option B: Docker Deployment

Create `Dockerfile` in backend:
```dockerfile
FROM python:3.10-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
```

Create `docker-compose.yml`:
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./backend/data:/app/data
    restart: unless-stopped

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
    restart: unless-stopped
```

```bash
docker-compose up -d
```

### 2. Frontend Deployment

#### Build for Production

```bash
cd frontend
npm install
npm run build
```

#### Option A: Serve with NGINX

```bash
# Install NGINX
sudo apt install nginx -y

# Copy build files
sudo cp -r dist/* /var/www/studentai/

# Configure NGINX
sudo nano /etc/nginx/sites-available/studentai
```

**NGINX configuration:**
```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /var/www/studentai;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/studentai /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### Option B: Deploy to Vercel (Frontend only)

```bash
npm install -g vercel
cd frontend
vercel --prod
```

### 3. SSL Certificate (Let's Encrypt)

```bash
sudo apt install certbot python3-certbot-nginx -y
sudo certbot --nginx -d your-domain.com
sudo systemctl restart nginx
```

## Environment Configuration

### Production .env Settings

```bash
# OpenAI
OPENAI_API_KEY=your_production_key
OPENAI_MODEL=gpt-4-turbo-preview

# Application
DEBUG=False
HOST=0.0.0.0
PORT=8000

# Security
SECRET_KEY=<generate-strong-secret-key>

# Email (Production SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-production-email@gmail.com
SMTP_PASSWORD=your-app-specific-password

# Twilio (SMS)
TWILIO_ACCOUNT_SID=your_sid
TWILIO_AUTH_TOKEN=your_token
TWILIO_PHONE_NUMBER=your_number

# Crisis Detection
ENABLE_PARENT_NOTIFICATION=True
CRISIS_KEYWORDS_THRESHOLD=0.7
```

## Monitoring & Logging

### 1. Application Logs

```bash
# View logs
sudo journalctl -u studentai -f

# Or if using Docker
docker-compose logs -f backend
```

### 2. Set Up Log Rotation

```bash
sudo nano /etc/logrotate.d/studentai
```

```
/home/studentai/Student_AI_Companion/backend/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    notifempty
    create 0640 studentai studentai
}
```

### 3. Monitoring with PM2 (Alternative to systemd)

```bash
# Install PM2
npm install -g pm2

# Start application
pm2 start ecosystem.config.js

# Save configuration
pm2 save
pm2 startup
```

**ecosystem.config.js:**
```javascript
module.exports = {
  apps: [{
    name: 'studentai-backend',
    script: 'venv/bin/uvicorn',
    args: 'app.main:app --host 0.0.0.0 --port 8000',
    cwd: '/home/studentai/Student_AI_Companion/backend',
    instances: 4,
    exec_mode: 'cluster',
    env: {
      NODE_ENV: 'production'
    }
  }]
}
```

## Security Checklist

- [ ] Change default SECRET_KEY
- [ ] Use HTTPS/SSL certificate
- [ ] Configure firewall (UFW/iptables)
- [ ] Set up fail2ban for SSH protection
- [ ] Enable CORS only for trusted domains
- [ ] Secure API keys (use environment variables)
- [ ] Regular security updates
- [ ] Implement rate limiting
- [ ] Backup student data regularly
- [ ] Monitor for suspicious activity

## Performance Optimization

### 1. Database Optimization
- Use PostgreSQL for production instead of JSON files
- Index frequently queried fields
- Regular VACUUM and ANALYZE

### 2. Caching
- Implement Redis for session storage
- Cache frequent vector store queries
- Cache thought-of-the-day

### 3. Load Balancing
- Use NGINX load balancing
- Multiple backend workers
- CDN for static assets

## Backup Strategy

### Daily Backups
```bash
#!/bin/bash
# backup.sh

DATE=$(date +%Y%m%d)
BACKUP_DIR="/backups/studentai/$DATE"

mkdir -p $BACKUP_DIR

# Backup data directory
tar -czf $BACKUP_DIR/data.tar.gz /home/studentai/Student_AI_Companion/backend/data

# Backup database (if using PostgreSQL)
# pg_dump studentai_db > $BACKUP_DIR/database.sql

# Upload to cloud storage (optional)
# aws s3 cp $BACKUP_DIR s3://your-bucket/backups/$DATE/ --recursive
```

Set up cron job:
```bash
crontab -e
# Add: 0 2 * * * /home/studentai/backup.sh
```

## Scaling

### Horizontal Scaling
- Deploy multiple backend instances
- Use load balancer (NGINX, HAProxy)
- Shared storage for data (NFS, S3)
- Centralized database (PostgreSQL)

### Vertical Scaling
- Increase worker processes
- Optimize ChromaDB settings
- Use faster storage (SSD/NVMe)

## Troubleshooting

### Backend Not Starting
```bash
# Check logs
sudo journalctl -u studentai -n 100

# Check if port is in use
sudo lsof -i :8000

# Test configuration
cd backend && source venv/bin/activate
python -m app.main
```

### High Memory Usage
- Reduce number of workers
- Optimize ChromaDB batch size
- Implement pagination for large responses

### Slow Response Times
- Check OpenAI API latency
- Optimize vector store queries
- Enable caching
- Profile code with cProfile

## Maintenance

### Regular Tasks
- Weekly: Review logs for errors
- Monthly: Update dependencies
- Quarterly: Security audit
- Annually: Renew SSL certificates

### Updates
```bash
cd Student_AI_Companion
git pull origin main

# Backend
cd backend
source venv/bin/activate
pip install -r requirements.txt --upgrade
sudo systemctl restart studentai

# Frontend
cd ../frontend
npm install
npm run build
sudo cp -r dist/* /var/www/studentai/
```

## Support

For deployment issues, contact the development team or create an issue on GitHub.
