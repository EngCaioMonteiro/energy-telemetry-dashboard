"""Admin configuration for the telemetry app."""

from django.contrib import admin

from .models import Alert, Line, Plant, Reading, Sensor


@admin.register(Plant)
class PlantAdmin(admin.ModelAdmin):
    list_display = ["name", "location", "created_at"]
    search_fields = ["name", "location"]


@admin.register(Line)
class LineAdmin(admin.ModelAdmin):
    list_display = ["name", "plant", "product", "target_output_per_hour"]
    list_filter = ["plant"]
    search_fields = ["name", "product"]


@admin.register(Sensor)
class SensorAdmin(admin.ModelAdmin):
    list_display = ["name", "line", "kind", "unit", "threshold_min", "threshold_max", "is_active"]
    list_filter = ["kind", "is_active", "line"]
    search_fields = ["name"]


@admin.register(Reading)
class ReadingAdmin(admin.ModelAdmin):
    list_display = ["sensor", "timestamp", "value"]
    list_filter = ["sensor__line", "sensor__kind"]
    date_hierarchy = "timestamp"


@admin.register(Alert)
class AlertAdmin(admin.ModelAdmin):
    list_display = ["sensor", "level", "message", "acknowledged", "created_at"]
    list_filter = ["level", "acknowledged"]
    search_fields = ["message"]
