#!/bin/bash

# Activate virtual environment
. /app/venv/bin/activate

# Run migrations
python manage.py migrate

# Create superuser
echo "from access.models import CustomUser; CustomUser.objects.create_superuser(username='uhollica666', email='ujwalpradhan@druksmart.com', password='Caelen@0312')" | python manage.py shell

# Start Gunicorn
gunicorn --config /app/gunicorn.conf.py hwss_qbs.wsgi:application

# Start Nginx
nginx -g 'daemon off;'