from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count
from django.utils.dateparse import parse_date
from .models import MoodEntry
from .serializers import MoodEntrySerializer


class MoodEntryListCreateView(generics.ListCreateAPIView):
    serializer_class = MoodEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        queryset = MoodEntry.objects.filter(user=self.request.user)
        start_date = self.request.query_params.get("start_date")
        end_date = self.request.query_params.get("end_date")
        parsed_start = None
        parsed_end = None
        if start_date:
            try:
                parsed_start = parse_date(start_date)
            except ValueError:
                parsed_start = None

            if parsed_start is None:
                raise ValidationError({"start_date": "Enter a valid date."})

        if end_date:
            try:
                parsed_end = parse_date(end_date)
            except ValueError:
                parsed_end = None

            if parsed_end is None:
                raise ValidationError({"end_date": "Enter a valid date."})

        if parsed_start and parsed_end and parsed_start > parsed_end:
            raise ValidationError({"date_range": "Start date can't be after end date."})

        if parsed_start:
            queryset = queryset.filter(created_at__date__gte=parsed_start)
            
        if parsed_end:
            queryset = queryset.filter(created_at__date__lte=parsed_end)

        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class MoodStatisticsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        mood_counts = (
            MoodEntry.objects
            .filter(user=request.user)
            .values("mood")
            .annotate(count=Count("id"))
            .order_by("mood")
        )
        total_entries = sum(item["count"] for item in mood_counts)

        return Response(
            {"total_entries": total_entries, "mood_breakdown": list(mood_counts)}
        )
