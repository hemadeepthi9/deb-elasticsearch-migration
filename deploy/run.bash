
mkdir -p /var/log/gunicorn
touch /var/log/gunicorn/debug.log

#Run Gunicorn for this project
nohup uwsgi --http :8080 --module backend.wsgi:application --procname-prefix cnext --workers 4 --threads 2 --harakiri 5000 --max-requests 50000 --http-timeout 5000 --socket myapp.sock --buffer-size 65536 --vacuum --master --enable-threads --logto /var/log/gunicorn/debug.log &
tail -f /var/log/gunicorn/*
