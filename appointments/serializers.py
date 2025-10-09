from rest_framework import serializers
from appointments.models import Appointment
from tests.models import LabTest


class AppointmentSerializer(serializers.ModelSerializer):
    test_ids = serializers.PrimaryKeyRelatedField(
        many=True, queryset=LabTest.objects.all(), write_only=True, source="tests"
    )

    class Meta:
        model = Appointment
        fields = (
            "id",
            "patient",
            "lab",
            "appointment_datetime",
            "status",
            "total_amount",
            "test_ids",
        )
        read_only_fields = ("status", "total_amount", "patient")


