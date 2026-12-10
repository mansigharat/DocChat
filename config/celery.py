import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('config')

app.config_from_object('django.conf:settings', namespace='CELERY')

app.autodiscover_tasks()


# Code                 	        Meaning
# import os         	    Access environment settings
# Celery('config')	        Create Celery application
# DJANGO_SETTINGS_MODULE	Tell Celery where Django settings live
# config_from_object()	    Load Celery settings from Django
# autodiscover_tasks()	    Find task files in Django apps

