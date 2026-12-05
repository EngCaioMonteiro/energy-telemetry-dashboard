"""API views for the telemetry dashboard."""

from datetime import timedelta

from django.db.models import Sum
from django.db.models.functions import TruncHour
from django.utils import timezone
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from .alerts import maybe_create_alert
from .models import Alert, Line, Plant, Reading, Sensor
from .serializers import (
    AlertSerializer,
    LineSerializer,
    PlantSerializer,
    ReadingSerializer,
    SensorSerializer,
)


class HealthView(APIView):
    """Simple liveness probe used by Docker and the frontend."""

    def get(self, request):
        return Response({"status": "ok"})


class PlantViewSet(viewsets.ModelViewSet):
    queryset = Plant.objects.all().order_by("name")
    serializer_class = PlantSerializer


class LineViewSet(viewsets.ModelViewSet):
    queryset = Line.objects.select_related("plant").all().order_by("name")
    serializer_class = LineSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        plant_id = self.request.query_params.get("plant")
        if plant_id:
            queryset = queryset.filter(plant_id=plant_id)
        return queryset


class SensorViewSet(viewsets.ModelViewSet):
    queryset = Sensor.objects.select_related("line").all().order_by("name")
    serializer_class = SensorSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        line_id = self.request.query_params.get("line")
        if line_id:
            queryset = queryset.filter(line_id=line_id)
        return queryset


class ReadingViewSet(viewsets.ModelViewSet):
    """Readings. Filter with ?sensor=, ?line=, ?since= and ?until= (ISO 8601).

    Creating a reading automatically evaluates its thresholds and may
    raise an alert.
    """

    queryset = Reading.objects.select_related("sensor").all()
    serializer_class = ReadingSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        params = self.request.query_params
        if params.get("sensor"):
            queryset = queryset.filter(sensor_id=params["sensor"])
        if params.get("line"):
            queryset = queryset.filter(sensor__line_id=params["line"])
        if params.get("since"):
            queryset = queryset.filter(timestamp__gte=params["since"])
        if params.get("until"):
            queryset = queryset.filter(timestamp__lte=params["until"])
        return queryset.order_by("-timestamp")

    def perform_create(self, serializer):
        reading = serializer.save()
        maybe_create_alert(reading.sensor, reading)


class AlertViewSet(viewsets.ModelViewSet):
    queryset = Alert.objects.select_related("sensor").all()
    serializer_class = AlertSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.query_params.get("active") == "true":
            queryset = queryset.filter(acknowledged=False)
        return queryset

    @action(detail=True, methods=["post"])
    def acknowledge(self, request, pk=None):
        alert = self.get_object()
        alert.acknowledged = True
        alert.save(update_fields=["acknowledged"])
        return Response(AlertSerializer(alert).data)


class SummaryView(APIView):
    """Dashboard summary: energy today, active alerts and production vs target."""

    def get(self, request):
        now = timezone.now()
        day_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        energy_today = (
            Reading.objects.filter(
                sensor__kind=Sensor.Kind.ENERGY, timestamp__gte=day_start
            ).aggregate(total=Sum("value"))["total"]
            or 0
        )
        production = []
        for line in Line.objects.all():
            produced = (
                Reading.objects.filter(
                    sensor__line=line,
                    sensor__kind=Sensor.Kind.PRODUCTION,
                    timestamp__gte=day_start,
                ).aggregate(total=Sum("value"))["total"]
                or 0
            )
            hours = max((now - day_start).total_seconds() / 3600, 1)
            production.append(
                {
                    "id": line.id,
                    "name": line.name,
                    "produced_today": round(produced, 1),
                    "target_today": round(line.target_output_per_hour * hours, 1),
                }
            )
        return Response(
            {
                "energy_today_kwh": round(energy_today, 2),
                "active_alerts": Alert.objects.filter(acknowledged=False).count(),
                "plants": Plant.objects.count(),
                "lines": Line.objects.count(),
                "sensors": Sensor.objects.count(),
                "production": production,
            }
        )


class LineEnergyView(APIView):
    """Hourly energy consumption (kWh) for one line over the last N hours."""

    def get(self, request, pk):
        hours = int(request.query_params.get("hours", 24))
        since = timezone.now() - timedelta(hours=hours)
        rows = (
            Reading.objects.filter(
                sensor__line_id=pk,
                sensor__kind=Sensor.Kind.ENERGY,
                timestamp__gte=since,
            )
            .annotate(hour=TruncHour("timestamp"))
            .values("hour")
            .annotate(total=Sum("value"))
            .order_by("hour")
        )
        return Response(
            [
                {"timestamp": row["hour"].isoformat(), "energy_kwh": round(row["total"], 2)}
                for row in rows
            ]
        )
