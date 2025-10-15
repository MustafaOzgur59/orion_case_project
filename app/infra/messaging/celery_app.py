import os
from celery import Celery

BROKER_URL = os.getenv("BROKER_URL", "amqp://guest:guest@localhost:5672//")

celery_app = Celery(
    "shop_tasks",
    broker=BROKER_URL,
    include=["workers.tasks"]
)

celery_app.conf.update(
    task_acks_late=True, # don't lose tasks if worker dies mid-task
    broker_connection_retry_on_startup=True,
    worker_prefetch_multiplier=4,
    task_default_delivery_mode=2,
    task_time_limit=600,
)

