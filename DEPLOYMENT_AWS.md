# AWS EC2 deployment outline

This is a practical production outline for Ubuntu EC2. Adjust usernames, paths, domain and security rules for your account.

## 1. Create the server

- Ubuntu LTS EC2 instance
- Allow inbound SSH 22 from your IP
- Allow HTTP 80 and HTTPS 443 publicly
- Attach an Elastic IP if the address must remain stable

## 2. Upload the project

Example destination:

```bash
/home/ubuntu/anjana_kitchen_django
```

## 3. Install system packages

```bash
sudo apt update
sudo apt install -y python3-venv python3-pip nginx unzip
cd /home/ubuntu/anjana_kitchen_django
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Configure environment

Create `/home/ubuntu/anjana_kitchen_django/.env.production`:

```text
DJANGO_SECRET_KEY=replace-with-a-long-random-value
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=anjanakitchen.com,www.anjanakitchen.com
DJANGO_CSRF_TRUSTED_ORIGINS=https://anjanakitchen.com,https://www.anjanakitchen.com
RESTAURANT_EMAIL=admin@anjanakitchen.com
STANDARD_DELIVERY_FEE=5.00
FREE_DELIVERY_MINIMUM=80.00
```

The included settings read operating-system variables. Load this file in the systemd service with `EnvironmentFile`.

## 5. Prepare Django

```bash
source .venv/bin/activate
python manage.py migrate
python manage.py seed_demo
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

## 6. Create a Gunicorn service

Create `/etc/systemd/system/anjana-kitchen.service`:

```ini
[Unit]
Description=Anjana Kitchen Django
After=network.target

[Service]
User=ubuntu
Group=www-data
WorkingDirectory=/home/ubuntu/anjana_kitchen_django
EnvironmentFile=/home/ubuntu/anjana_kitchen_django/.env.production
ExecStart=/home/ubuntu/anjana_kitchen_django/.venv/bin/gunicorn --workers 3 --bind unix:/run/anjana-kitchen.sock config.wsgi:application
Restart=always

[Install]
WantedBy=multi-user.target
```

Start it:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now anjana-kitchen
sudo systemctl status anjana-kitchen
```

## 7. Configure Nginx

Create `/etc/nginx/sites-available/anjana-kitchen`:

```nginx
server {
    listen 80;
    server_name anjanakitchen.com www.anjanakitchen.com;

    location /static/ {
        alias /home/ubuntu/anjana_kitchen_django/staticfiles/;
    }

    location /media/ {
        alias /home/ubuntu/anjana_kitchen_django/media/;
    }

    location / {
        include proxy_params;
        proxy_pass http://unix:/run/anjana-kitchen.sock;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/anjana-kitchen /etc/nginx/sites-enabled/anjana-kitchen
sudo nginx -t
sudo systemctl reload nginx
```

## 8. Connect the Bluehost domain

In the DNS manager for the domain:

- Set the root `A` record to the EC2 Elastic IP
- Set the `www` record as a CNAME to the root domain or another A record to the same IP
- Remove conflicting records only after confirming what they currently serve

DNS changes can take time to propagate.

## 9. Add HTTPS

Install Certbot and request certificates after DNS points to the server:

```bash
sudo apt install -y certbot python3-certbot-nginx
sudo certbot --nginx -d anjanakitchen.com -d www.anjanakitchen.com
```

## 10. Updating later

```bash
cd /home/ubuntu/anjana_kitchen_django
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
sudo systemctl restart anjana-kitchen
```

For a high-traffic production deployment, move from SQLite to PostgreSQL and use managed storage for uploaded media.
