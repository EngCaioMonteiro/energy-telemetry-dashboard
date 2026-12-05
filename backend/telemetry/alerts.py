"""Threshold evaluation and alert creation for sensor readings."""

from datetime import timedelta

from django.utils import timezone

from .models import Alert


def evaluate_reading(sensor, value):
    """Return ``"warning"``, ``"critical"`` or ``None`` for a reading value.

    A value outside the configured range is a warning; a value more than
    10% beyond the threshold is critical.
    """
    if sensor.threshold_max is not None and value > sensor.threshold_max:
        return "critical" if value > sensor.threshold_max * 1.1 else "warning"
    if sensor.threshold_min is not None and value < sensor.threshold_min:
        return "critical" if value < sensor.threshold_min * 0.9 else "warning"
    return None


def maybe_create_alert(sensor, reading):
    """Create an alert for a reading that breaches its thresholds.

    At most one unacknowledged alert per sensor/level per hour is created,
    so a noisy sensor does not flood the alert list.
    """
    level = evaluate_reading(sensor, reading.value)
    if level is None:
        return None
    one_hour_ago = timezone.now() - timedelta(hours=1)
    if Alert.objects.filter(
        sensor=sensor, level=level, acknowledged=False, created_at__gte=one_hour_ago
    ).exists():
        return None
    return Alert.objects.create(
        sensor=sensor,
        reading=reading,
        level=level,
        message=(
            f"{sensor.name} reading {reading.value:.2f} {sensor.unit} "
            "is outside the configured range."
        ),
    )
