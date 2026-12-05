"""Serializers for the telemetry API."""

from rest_framework import serializers

from .models import Alert, Line, Plant, Reading, Sensor


class PlantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plant
        fields = ["id", "name", "location", "description", "created_at"]


class LineSerializer(serializers.ModelSerializer):
    sensors_count = serializers.SerializerMethodField()

    class Meta:
        model = Line
        fields = [
            "id",
            "plant",
            "name",
            "product",
            "target_output_per_hour",
            "sensors_count",
            "created_at",
        ]

    def get_sensors_count(self, obj):
        return obj.sensors.count()


class SensorSerializer(serializers.ModelSerializer):
    latest_value = serializers.SerializerMethodField()

    class Meta:
        model = Sensor
        fields = [
            "id",
            "line",
            "name",
            "kind",
            "unit",
            "threshold_min",
            "threshold_max",
            "is_active",
            "latest_value",
            "created_at",
        ]

    def get_latest_value(self, obj):
        latest = obj.readings.order_by("-timestamp").first()
        return latest.value if latest else None


class ReadingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reading
        fields = ["id", "sensor", "timestamp", "value"]


class AlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = Alert
        fields = [
            "id",
            "sensor",
            "reading",
            "level",
            "message",
            "acknowledged",
            "created_at",
        ]
