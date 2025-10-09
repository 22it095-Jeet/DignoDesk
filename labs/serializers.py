from rest_framework import serializers

from .models import Laboratory
from tests.models import LabTest, MasterTest


class MasterTestSerializer(serializers.ModelSerializer):
    class Meta:
        model = MasterTest
        fields = ("id", "name", "short_name", "category", "description")


class LabTestSerializer(serializers.ModelSerializer):
    master_test = MasterTestSerializer(read_only=True)
    master_test_id = serializers.PrimaryKeyRelatedField(
        queryset=MasterTest.objects.all(), source="master_test", write_only=True
    )

    class Meta:
        model = LabTest
        fields = ("id", "master_test", "master_test_id", "price", "is_available")
        read_only_fields = ("id", "master_test")


class LaboratorySerializer(serializers.ModelSerializer):
    lab_tests = LabTestSerializer(many=True, read_only=True)

    class Meta:
        model = Laboratory
        fields = (
            "id",
            "name",
            "address_line",
            "city",
            "district",
            "state",
            "pincode",
            "phone_number",
            "is_verified",
            "lab_tests",
        )
        read_only_fields = ("is_verified",)


