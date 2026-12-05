"""URL routing for the telemetry API."""

from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AlertViewSet,
    LineEnergyView,
    LineViewSet,
    PlantViewSet,
    ReadingViewSet,
    SensorViewSet,
    SummaryView,
)

router = DefaultRouter()
router.register("plants", PlantViewSet)
router.register("lines", LineViewSet)
router.register("sensors", SensorViewSet)
router.register("readings", ReadingViewSet)
router.register("alerts", AlertViewSet)

urlpatterns = [
    path("", include(router.urls)),
    path("summary/", SummaryView.as_view(), name="summary"),
    path("lines/<int:pk>/energy/", LineEnergyView.as_view(), name="line-energy"),
]
