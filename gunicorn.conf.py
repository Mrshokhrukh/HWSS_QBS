# gunicorn.conf.py
bind = '0.0.0.0:8686'
workers = 6
accesslog = '-'
errorlog = '-'