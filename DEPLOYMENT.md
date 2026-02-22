# Production Deployment Guide
# Smart AI-Enabled LPU Campus Management System

## Pre-Deployment Checklist

### 1. Security
- [ ] Change SECRET_KEY in .env
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Setup HTTPS/SSL certificates
- [ ] Enable CSRF protection
- [ ] Setup CORS properly (only allow your domain)
- [ ] Configure secure cookies:
  ```
  SESSION_COOKIE_SECURE = True
  CSRF_COOKIE_SECURE = True
  SESSION_COOKIE_HTTPONLY = True
  CSRF_COOKIE_HTTPONLY = True
  ```

### 2. Database
- [ ] Setup PostgreSQL 12+
- [ ] Create database: `createdb campus_system_db`
- [ ] Create user and grant permissions:
  ```sql
  CREATE USER campus_user WITH PASSWORD 'strong_password';
  GRANT ALL PRIVILEGES ON DATABASE campus_system_db TO campus_user;
  ```
- [ ] Run migrations: `python manage.py migrate`
- [ ] Create superuser: `python manage.py createsuperuser`
- [ ] Setup automated backups

### 3. Static Files & Media
- [ ] Configure S3/CloudFront for static files (optional)
- [ ] Run: `python manage.py collectstatic`
- [ ] Setup media file storage
- [ ] Configure Nginx to serve static files

### 4. Email Configuration
- [ ] Setup SendGrid/Gmail SMTP:
  ```
  EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
  EMAIL_HOST = 'smtp.gmail.com'
  EMAIL_HOST_USER = 'your-email@gmail.com'
  EMAIL_HOST_PASSWORD = 'your-app-password'  # Use app-specific password
  EMAIL_PORT = 587
  EMAIL_USE_TLS = True
  ```

### 5. Cache Setup
- [ ] Install Redis: `apt-get install redis-server`
- [ ] Configure Redis:
  ```
  CACHES = {
      'default': {
          'BACKEND': 'django_redis.cache.RedisCache',
          'LOCATION': 'redis://127.0.0.1:6379/1',
          'OPTIONS': {
              'CLIENT_CLASS': 'django_redis.client.DefaultClient',
          }
      }
  }
  ```

### 6. Logging & Monitoring
- [ ] Configure logging to file
- [ ] Setup error tracking (Sentry)
- [ ] Configure application monitoring
- [ ] Setup log rotation

### 7. Deployment Options

## Option A: Docker Compose (Recommended)

```bash
# 1. Clone repository
git clone <repo-url>
cd campus_system/smart-campus

# 2. Create .env file
cp .env.example .env
# Edit .env with production values

# 3. Build and start
docker-compose -f docker-compose.yml up -d

# 4. Run migrations
docker-compose exec web python manage.py migrate

# 5. Create superuser
docker-compose exec web python manage.py createsuperuser

# 6. Access at http://your-domain
```

## Option B: Manual Linux/Ubuntu Deployment

```bash
# 1. SSH into server
ssh user@your-server-ip

# 2. Update system
sudo apt-get update && apt-get upgrade -y

# 3. Install dependencies
sudo apt-get install -y python3.10 python3-pip python3-venv \
    postgresql postgresql-contrib nginx redis-server git

# 4. Clone and setup project
cd /home/user
git clone <repo-url>
cd campus_system/smart-campus

# 5. Create virtual environment
python3 -m venv venv
source venv/bin/activate

# 6. Install requirements
pip install -r requirements.txt

# 7. Configure .env
cp .env.example .env
nano .env  # Edit with production values

# 8. Database setup
sudo -u postgres createdb campus_system_db
sudo -u postgres createuser campus_user
# Run migrations as shown below

# 9. Collect static files
python manage.py collectstatic --noinput

# 10. Test server
python manage.py runserver 0.0.0.0:8000

# 11. Setup Gunicorn
pip install gunicorn
gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers 4

# 12. Create systemd service
sudo nano /etc/systemd/system/campus.service
```

## Systemd Service File (for manual deployment)

Create `/etc/systemd/system/campus.service`:

```ini
[Unit]
Description=Smart Campus Management System
After=network.target postgresql.service

[Service]
Type=notify
User=www-data
Group=www-data
WorkingDirectory=/home/user/campus_system/smart-campus
Environment="PATH=/home/user/campus_system/smart-campus/venv/bin"
ExecStart=/home/user/campus_system/smart-campus/venv/bin/gunicorn \
    --workers 4 \
    --worker-class sync \
    --worker-tmp-dir /dev/shm \
    --bind unix:/run/gunicorn.sock \
    config.wsgi:application

[Install]
WantedBy=multi-user.target
```

Enable service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable campus
sudo systemctl start campus
```

## Nginx Configuration

Create `/etc/nginx/sites-available/campus`:

```nginx
upstream campus {
    server unix:/run/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

    client_max_body_size 20M;

    location /static/ {
        alias /home/user/campus_system/smart-campus/staticfiles/;
    }

    location /media/ {
        alias /home/user/campus_system/smart-campus/media/;
    }

    location / {
        proxy_pass http://campus;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/campus /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

## SSL Certificate (Let's Encrypt)

```bash
# Install certbot
sudo apt-get install certbot python3-certbot-nginx

# Get certificate
sudo certbot certonly --nginx -d your-domain.com

# Auto-renewal
sudo systemctl enable certbot.timer
sudo systemctl start certbot.timer
```

## Database Backup Strategy

```bash
# Daily backup script at /usr/local/bin/backup-campus.sh
#!/bin/bash
BACKUP_DIR="/backups/campus"
DATE=$(date +%Y%m%d_%H%M%S)
pg_dump -h localhost -U campus_user campus_system_db | \
    gzip > $BACKUP_DIR/campus_db_$DATE.sql.gz
# Keep only last 30 days
find $BACKUP_DIR -name "*.sql.gz" -mtime +30 -delete
```

Add to crontab:
```
0 2 * * * /usr/local/bin/backup-campus.sh
```

## Monitoring & Alerts

### Using Sentry for Error Tracking:

1. Create Sentry account at sentry.io
2. Install: `pip install sentry-sdk`
3. Initialize in settings.py:

```python
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="<your-sentry-dsn>",
    integrations=[DjangoIntegration()],
    traces_sample_rate=0.1,
    send_default_pii=False
)
```

### Using New Relic for APM:

1. Create account at newrelic.com
2. Install: `pip install newrelic`
3. Run: `newrelic-admin run-program gunicorn ...`

## Performance Optimization

```python
# In settings for production

# Enable compression
MIDDLEWARE += ['django.middleware.gzip.GZipMiddleware']

# More aggressive caching
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/0',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
            'SOCKET_CONNECT_TIMEOUT': 5,
            'SOCKET_TIMEOUT': 5,
            'COMPRESSOR': 'django_redis.compressors.zlib.ZlibCompressor',
        },
        'KEY_PREFIX': 'campus_',
        'TIMEOUT': 86400,
    }
}

# Database connection pooling
DATABASES = {
    'default': {
        # ... other config ...
        'CONN_MAX_AGE': 600,
        'OPTIONS': {
            'connect_timeout': 10,
        }
    }
}

# HTTP caching headers
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Database query optimization
DEBUG_SQL_QUERIES = False
```

## Scaling Considerations

1. **Load Balancing**: Use Nginx upstream or AWS load balancer
2. **Database Replication**: Setup PostgreSQL replication for high availability
3. **Redis Cluster**: Setup Redis cluster for distributed caching
4. **Celery Workers**: Multiple workers for async tasks
5. **CDN**: CloudFront/CloudFlare for static files

## Troubleshooting

### 500 Internal Server Error
```
# Check logs
tail -f logs/campus_system.log
tail -f logs/security.log

# Check database connection
python manage.py dbshell

# Check syntax
python manage.py check
```

### Static files not loading
```
python manage.py collectstatic --noinput --clear
# Check Nginx configuration serving /static/
```

### Email not sending
```
# Test email
python manage.py shell
>>> from django.core.mail import send_mail
>>> send_mail('Test', 'Test message', 'from@example.com', ['to@example.com'])
```

## Production Readiness Checklist

- [ ] DEBUG = False
- [ ] ALLOWED_HOSTS configured
- [ ] SECRET_KEY changed
- [ ] SSL/HTTPS enabled
- [ ] Database backed up
- [ ] Error tracking (Sentry) configured
- [ ] Email configured
- [ ] Redis caching working
- [ ] Static files collected
- [ ] Database migrations run
- [ ] Superuser created
- [ ] Nginx reverse proxy setup
- [ ] Firewall rules configured
- [ ] Monitoring alerts configured
- [ ] Daily backups scheduled
- [ ] Documentation updated

## Support & Rollback

If something goes wrong:

```bash
# Rollback database
pg_restore -d campus_system_db backup_file.dump

# Rollback code
git revert <commit-hash>
git push production main

# Restart application
sudo systemctl restart campus

# Check status
sudo systemctl status campus
```

---

**Last Updated:** February 21, 2026
**Version:** 1.0.0 Production Deployment Guide
