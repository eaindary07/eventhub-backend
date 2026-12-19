from django.conf import settings
from django.db import models
from django.db.models import F, Q


class Category(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)

    class Meta:
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class EventManager(models.Manager):
    def active_with_details(self):
        """Task 3: avoids the N+1 problem with one JOIN query."""
        return (
            self.filter(is_active=True)
            .select_related("category", "organizer")
        )

    def cheap_or_webdev(self):
        """Price < 50 OR category slug is 'web-dev'."""
        return self.filter(Q(price__lt=50) | Q(category__slug="web-dev"))

    def overbooked(self):
        """Registered attendees exceed max_capacity."""
        return self.filter(registered_attendees__gt=F("max_capacity"))


class Event(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.CASCADE, related_name="events"
    )
    organizer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="organized_events",
    )
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    max_capacity = models.PositiveIntegerField()
    registered_attendees = models.PositiveIntegerField(default=0)
    start_date = models.DateTimeField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventManager()

    def __str__(self):
        return self.title