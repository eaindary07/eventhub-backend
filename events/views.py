from rest_framework import generics
from .models import Category, Event
from .serializers import CategorySerializer, EventSerializer


class CategoryListView(generics.ListAPIView):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer


class EventListCreateView(generics.ListCreateAPIView):
    serializer_class = EventSerializer

    def get_queryset(self):
        qs = Event.objects.active_with_details()
        category = self.request.query_params.get("category")
        max_price = self.request.query_params.get("max_price")
        if category:
            qs = qs.filter(category__slug=category)
        if max_price:
            qs = qs.filter(price__lte=max_price)
        return qs

    def perform_create(self, serializer):
        serializer.save(organizer=self.request.user)


class EventDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Event.objects.select_related("category", "organizer")
    serializer_class = EventSerializer