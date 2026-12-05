"""Seed the database with a fictional plant, lines, sensors and readings.

All data is simulated. Nothing here comes from any real employer or client:
the plant, lines and products are invented for demonstration purposes.
"""

from django.core.management import call_command
from django.core.management.base import BaseCommand

from telemetry.models import Line, Plant, Sensor

LINES = [
    {"name": "Assembly Line A", "product": "Electric motors", "target_output_per_hour": 120},
    {"name": "Packaging Line B", "product": "Control panels", "target_output_per_hour": 90},
    {"name": "Machining Line C", "product": "Metal housings", "target_output_per_hour": 60},
]

SENSORS = [
    {
        "name": "Energy consumption",
        "kind": Sensor.Kind.ENERGY,
        "unit": "kWh",
        "threshold_min": 0,
        "threshold_max": 45,
    },
    {
        "name": "Power draw",
        "kind": Sensor.Kind.POWER,
        "unit": "kW",
        "threshold_min": 0,
        "threshold_max": 120,
    },
    {
        "name": "Motor temperature",
        "kind": Sensor.Kind.TEMPERATURE,
        "unit": "°C",
        "threshold_min": 15,
        "threshold_max": 75,
    },
    {
        "name": "Vibration",
        "kind": Sensor.Kind.VIBRATION,
        "unit": "mm/s",
        "threshold_min": 0,
        "threshold_max": 4.5,
    },
    {
        "name": "Units produced",
        "kind": Sensor.Kind.PRODUCTION,
        "unit": "units",
        "threshold_min": 0,
        "threshold_max": 200,
    },
]


class Command(BaseCommand):
    help = "Create demo plant, lines and sensors with simulated data (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force", action="store_true", help="Recreate demo data even if it already exists."
        )
        parser.add_argument(
            "--hours", type=int, default=48, help="Hours of simulated readings to generate."
        )

    def handle(self, *args, **options):
        if Plant.objects.exists() and not options["force"]:
            self.stdout.write(
                self.style.WARNING("Demo data already exists. Use --force to recreate it.")
            )
            return
        if options["force"]:
            Plant.objects.all().delete()

        plant = Plant.objects.create(
            name="Atlas Industrial Plant — Unit 1",
            location="Extrema, MG (simulated)",
            description=(
                "Fictional industrial plant used to demonstrate the telemetry "
                "dashboard. All data is simulated."
            ),
        )
        for line_data in LINES:
            line = Line.objects.create(plant=plant, **line_data)
            for sensor_data in SENSORS:
                Sensor.objects.create(line=line, **sensor_data)

        self.stdout.write(
            self.style.SUCCESS(
                f"Created plant '{plant}' with {len(LINES)} lines "
                f"and {len(LINES) * len(SENSORS)} sensors."
            )
        )
        call_command("generate_readings", hours=options["hours"])
