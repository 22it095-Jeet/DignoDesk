from django import forms
from django.forms import modelformset_factory
from .models import ReportResult


class ReportResultForm(forms.ModelForm):
    class Meta:
        model = ReportResult
        fields = ("parameter_name", "value", "unit", "reference_range", "is_abnormal")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Parameter name should be prefilled and non-editable
        self.fields["parameter_name"].disabled = True


def build_prefilled_report_result_formset(report, **kwargs):
    existing = ReportResult.objects.filter(report=report)
    if existing.exists():
        FormSetExisting = modelformset_factory(
            ReportResult,
            form=ReportResultForm,
            fields=("parameter_name", "value", "unit", "reference_range", "is_abnormal"),
            extra=0,
            can_delete=False,
        )
        return FormSetExisting(queryset=existing, **kwargs)
    # No existing results: prefill from appointment tests
    initial = []
    appt = getattr(report.sample, "appointment", None)
    if appt is not None:
        for lab_test in appt.tests.select_related("master_test").all():
            mt = getattr(lab_test, "master_test", None)
            if mt is not None:
                initial.append({"parameter_name": mt.name})
    if not initial:
        initial = [{}]
    FormSetInitial = modelformset_factory(
        ReportResult,
        form=ReportResultForm,
        fields=("parameter_name", "value", "unit", "reference_range", "is_abnormal"),
        extra=len(initial),
        can_delete=False,
    )
    return FormSetInitial(queryset=ReportResult.objects.none(), initial=initial, **kwargs)


