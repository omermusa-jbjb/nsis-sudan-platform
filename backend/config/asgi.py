import os
from django.core.wsgi import get_wsgi_application
from uvicorn.middleware.wsgi import WSGIMiddleware

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django_wsgi_app = get_wsgi_application()
application = WSGIMiddleware(django_wsgi_app)
