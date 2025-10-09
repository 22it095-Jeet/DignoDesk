from rest_framework import serializers
from .models import Sample, Report, ReportResult


class SampleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sample
        fields = ("sample_id", "status", "appointment")
        read_only_fields = ("appointment",)


class ReportResultSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReportResult
        fields = ("id", "parameter_name", "value", "unit", "reference_range", "is_abnormal")


class ReportSerializer(serializers.ModelSerializer):
    results = ReportResultSerializer(many=True, read_only=True)

    class Meta:
        model = Report
        fields = ("id", "report_id", "generated_at", "sample", "results")


