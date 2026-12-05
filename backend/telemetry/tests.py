"""Tests for threshold evaluation, the API and the demo seed command."""

from django.core.management import call_command
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APITestCase

from .alerts import evaluate_reading
from .models import Alert, Line, Plant, Reading, Sensor


def make_sensor(**overrides):
    plant = Plant.objects.create(name="Test Plant", location="Nowhere")
    line = Line.objects.create(
        plant=plant, name="Line 1", product="Widgets", target_output_per_hour=100
    )
    defaults = {
        "name": "Energy",
        "kind": Sensor.Kind.ENERGY,
        "unit": "kWh",
        "threshold_min": 0,
        "threshold_max": 45,
    }
    defaults.update(overrides)
    return Sensor.objects.create(line=line, **defaults)


class EvaluateReadingTests(TestCase):
    def test_within_range_returns_none(self):
        sensor = make_sensor()
        self.assertIsNone(evaluate_reading(sensor, 30))

    def test_above_max_is_warning_then_critical(self):
        sensor = make_sensor()
        self.assertEqual(evaluate_reading(sensor, 46), "warning")
        self.assertEqual(evaluate_reading(sensor, 60), "critical")

    def test_below_min_is_warning_then_critical(self):
        sensor = make_sensor(threshold_min=10)
        self.assertEqual(evaluate_reading(sensor, 9.5), "warning")
        self.assertEqual(evaluate_reading(sensor, 5), "critical")


class TelemetryApiTests(APITestCase):
    def setUp(self):
        self.sensor = make_sensor()
        self.line = self.sensor.line

    def test_create_plant(self):
        response = self.client.post(
            "/api/plants/", {"name": "New Plant", "location": "Somewhere"}, format="json"
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Plant.objects.count(), 2)

    def test_list_sensors(self):
        response = self.client.get("/api/sensors/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.data["results"]), 1)

    def test_reading_above_threshold_creates_alert(self):
        response = self.client.post(
            "/api/readings/",
            {
                "sensor": self.sensor.id,
                "timestamp": timezone.now().isoformat(),
                "value": 80,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Alert.objects.count(), 1)
        self.assertEqual(Alert.objects.first().level, "critical")

    def test_reading_within_range_creates_no_alert(self):
        response = self.client.post(
            "/api/readings/",
            {
                "sensor": self.sensor.id,
                "timestamp": timezone.now().isoformat(),
                "value": 20,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Alert.objects.count(), 0)

    def test_summary_endpoint(self):
        Reading.objects.create(sensor=self.sensor, timestamp=timezone.now(), value=20)
        response = self.client.get("/api/summary/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("energy_today_kwh", response.data)
        self.assertIn("active_alerts", response.data)
        self.assertIn("production", response.data)
        self.assertEqual(response.data["energy_today_kwh"], 20)

    def test_line_energy_series(self):
        Reading.objects.create(sensor=self.sensor, timestamp=timezone.now(), value=20)
        response = self.client.get(f"/api/lines/{self.line.id}/energy/?hours=24")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(len(response.data) >= 1)
        self.assertEqual(response.data[0]["energy_kwh"], 20)

    def test_acknowledge_alert(self):
        alert = Alert.objects.create(
            sensor=self.sensor, level="warning", message="Test alert"
        )
        response = self.client.post(f"/api/alerts/{alert.id}/acknowledge/")
        self.assertEqual(response.status_code, 200)
        alert.refresh_from_db()
        self.assertTrue(alert.acknowledged)


class SeedDemoTests(TestCase):
    def test_seed_demo_creates_demo_data(self):
        call_command("seed_demo", hours=1)
        self.assertEqual(Plant.objects.count(), 1)
        self.assertEqual(Line.objects.count(), 3)
        self.assertEqual(Sensor.objects.count(), 15)
        self.assertTrue(Reading.objects.exists())
