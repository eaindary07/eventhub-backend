from rest_framework import serializers
from .models import Category, Event


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "slug"]


class EventSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source="category.name")
    organizer_email = serializers.ReadOnlyField(source="organizer.email")

    class Meta:
        model = Event
        fields = [
            "id", "title", "description", "category", "category_name",
            "organizer", "organizer_email", "price", "max_capacity",
            "registered_attendees", "start_date", "is_active", "created_at",
        ]
        read_only_fields = ["id", "organizer", "created_at"]

    def validate_price(self, value):
        if value < 0:
            raise serializers.ValidationError("Price cannot be negative.")
        return value

    def validate(self, data):
        capacity = data.get("max_capacity", getattr(self.instance, "max_capacity", None))
        registered = data.get("registered_attendees", getattr(self.instance, "registered_attendees", 0))
        if capacity is not None and registered > capacity:
            raise serializers.ValidationError(
                "registered_attendees cannot exceed max_capacity."
            )
        return data