import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.utils import timezone
from events.models import Category, Event

User = get_user_model()

# ---- sample data (safe to run more than once) ----
org, _ = User.objects.get_or_create(email="organizer@eventhub.com")
org.set_password("lab-pass-123")
org.save()

webdev, _ = Category.objects.get_or_create(name="Web Dev", slug="web-dev")
data, _ = Category.objects.get_or_create(name="Data Science", slug="data-science")

samples = [
    ("Django Basics", webdev, 120, 50, 20, True),
    ("Intro to Pandas", data, 30, 40, 45, True),
    ("AI Summit", data, 200, 100, 80, True),
    ("Old Webinar", webdev, 10, 30, 5, False),
]
for title, cat, price, cap, reg, active in samples:
    Event.objects.get_or_create(
        title=title,
        defaults=dict(
            category=cat, organizer=org, price=price, max_capacity=cap,
            registered_attendees=reg, start_date=timezone.now(), is_active=active,
        ),
    )

# ---- 1. N+1 problem (before) ----
with CaptureQueriesContext(connection) as slow:
    for e in Event.objects.filter(is_active=True):
        _ = e.category.name, e.organizer.email
print("BEFORE (N+1):", len(slow), "queries")

# ---- 2. Fixed with custom manager (after) ----
with CaptureQueriesContext(connection) as fast:
    for e in Event.objects.active_with_details():
        _ = e.category.name, e.organizer.email
print("AFTER  (select_related):", len(fast), "queries")

# ---- 3. Q object: price < 50 OR category slug 'web-dev' ----
print("\nQ lookup (price < 50 OR web-dev):")
for e in Event.objects.cheap_or_webdev():
    print("  -", e.title, e.price, e.category.slug)

# ---- 4. F expression: registered > max_capacity ----
print("\nF expression (registered > max_capacity):")
for e in Event.objects.overbooked():
    print("  -", e.title, e.registered_attendees, ">", e.max_capacity)