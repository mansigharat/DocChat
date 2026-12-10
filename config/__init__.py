from .celery import app as celery_app

__all__ = ('celery_app',)

# - from .celery import app: Imports the Celery application we created.
# - as celery_app: Gives it the name celery_app.
# - __all__: Declares what should be exposed when this package is imported.