"""Models for industrial plants, production lines, sensors, readings and alerts."""

from django.db import models


class Plant(models.Model):
    """An industrial site (fictional in the demo data)."""

    name = models.CharField(max_length=120)
    location = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Line(models.Model):
    """A production line inside a plant."""

    plant = models.ForeignKey(Plant, related_name="lines", on_delete=models.CASCADE)
    name = models.CharField(max_length=120)
    product = models.CharField(max_length=120, blank=True)
    target_output_per_hour = models.PositiveIntegerField(
        default=0, help_text="Target units produced per hour."
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.plant.name} — {self.name}"


class Sensor(models.Model):
    """A sensor attached to a production line."""

    class Kind(models.TextChoices):
        ENERGY = "energy", "Energy"
        POWER = "power", "Power"
        TEMPERATURE = "temperature", "Temperature"
        VIBRATION = "vibration", "Vibration"
        PRODUCTION = "production", "Production"

    line = models.ForeignKey(Line, related_name="sensors", on_delete=models.CASCADE)
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.ENERGY)
    unit = models.CharField(max_length=20)
    threshold_min = models.FloatField(null=True, blank=True)
    threshold_max = models.FloatField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.line.name} — {self.name}"


class Reading(models.Model):
    """A single telemetry reading from a sensor."""

    sensor = models.ForeignKey(Sensor, related_name="readings", on_delete=models.CASCADE)
    timestamp = models.DateTimeField(db_index=True)
    value = models.FloatField()

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.sensor} @ {self.timestamp}: {self.value}"


class Alert(models.Model):
    """A threshold breach raised by a sensor reading."""

    class Level(models.TextChoices):
        WARNING = "warning", "Warning"
        CRITICAL = "critical", "Critical"

    sensor = models.ForeignKey(Sensor, related_name="alerts", on_delete=models.CASCADE)
    reading = models.ForeignKey(
        Reading, related_name="alerts", null=True, blank=True, on_delete=models.SET_NULL
    )
    level = models.CharField(max_length=10, choices=Level.choices)
    message = models.CharField(max_length=255)
    acknowledged = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.level}] {self.sensor}: {self.message}"
