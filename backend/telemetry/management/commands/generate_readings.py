"""Generate simulated telemetry readings for all active sensors.

Readings follow a realistic daily pattern: production ramps up in the
morning, peaks during working hours and winds down at night. Values that
breach a sensor's thresholds raise alerts (at most one per sensor/hour).
"""

import math
import random
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from telemetry.alerts import evaluate_reading
from telemetry.models import Alert, Reading, Sensor


def base_value(sensor, dt):
    """Realistic simulated value for a sensor at a given time."""
    hour = dt.hour + dt.minute / 60
    if 6 <= hour < 22:
        # Production ramps up 06:00-08:00, peaks 08:00-18:00, winds down by 22:00.
        activity = 0.55 + 0.45 * math.sin(math.pi * (hour - 6) / 16)
    else:
        activity = 0.08
    noise = random.gauss(0, 1)
    if sensor.kind == Sensor.Kind.ENERGY:
        return max(0.0, (26 + 14 * activity) + noise * 2.0)
    if sensor.kind == Sensor.Kind.POWER:
        return max(0.0, (62 + 38 * activity) + noise * 4.0)
    if sensor.kind == Sensor.Kind.TEMPERATURE:
        return max(0.0, (48 + 14 * activity) + noise * 1.5)
    if sensor.kind == Sensor.Kind.VIBRATION:
        return max(0.0, (1.6 + 1.1 * activity) + abs(noise) * 0.25)
    if sensor.kind == Sensor.Kind.PRODUCTION:
        per_hour = sensor.line.target_output_per_hour
        return max(0.0, (per_hour / 4) * activity + noise * 2.0)
    return 0.0


class Command(BaseCommand):
    help = "Generate simulated telemetry readings for all active sensors."

    def add_arguments(self, parser):
        parser.add_argument("--hours", type=int, default=48, help="Hours of history to generate.")
        parser.add_argument(
            "--interval-minutes", type=int, default=15, help="Minutes between readings."
        )
        parser.add_argument("--seed", type=int, default=None, help="Random seed for reproducibility.")

    def handle(self, *args, **options):
        if options["seed"] is not None:
            random.seed(options["seed"])
        now = timezone.now().replace(second=0, microsecond=0)
        start = now - timedelta(hours=options["hours"])
        sensors = list(Sensor.objects.filter(is_active=True).select_related("line"))
        if not sensors:
            self.stdout.write(self.style.WARNING("No active sensors found. Run seed_demo first."))
            return

        readings, alerts = [], []
        last_alert_at = {}
        current = start
        while current <= now:
            for sensor in sensors:
                value = round(base_value(sensor, current), 2)
                readings.append(Reading(sensor=sensor, timestamp=current, value=value))
                level = evaluate_reading(sensor, value)
                if level:
                    previous = last_alert_at.get(sensor.id)
                    if previous is None or (current - previous) >= timedelta(hours=1):
                        alerts.append(
                            Alert(
                                sensor=sensor,
                                level=level,
                                message=(
                                    f"{sensor.name} reading {value:.2f} {sensor.unit} "
                                    "is outside the configured range."
                                ),
                            )
                        )
                        last_alert_at[sensor.id] = current
            current += timedelta(minutes=options["interval_minutes"])

        Reading.objects.bulk_create(readings, batch_size=1000)
        Alert.objects.bulk_create(alerts, batch_size=1000)
        self.stdout.write(
            self.style.SUCCESS(
                f"Generated {len(readings)} readings and {len(alerts)} alerts "
                f"for {len(sensors)} sensors."
            )
        )
