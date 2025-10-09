from django.shortcuts import get_object_or_404
from django.template.loader import render_to_string
from django.http import HttpResponse
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from users.permissions import IsLabOwner, IsPatientUser
from .models import Sample, Report, ReportResult
from .serializers import SampleSerializer, ReportSerializer, ReportResultSerializer
from .forms import build_prefilled_report_result_formset
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from tests.models import MasterTest, LabTest
from django.utils import timezone
from billing.models import Invoice
from .ai_utils import generate_report_summary
from django.contrib import messages


class UpdateSampleStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsLabOwner]

    def patch(self, request, sample_id):
        sample = get_object_or_404(Sample, sample_id=sample_id)
        serializer = SampleSerializer(sample, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def post(self, request, sample_id):
        # HTMX form posts use POST; return a small HTML snippet
        sample = get_object_or_404(Sample, sample_id=sample_id)
        serializer = SampleSerializer(sample, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return HttpResponse('<div class="alert alert-success">Status Updated!</div>')


class AddReportResultsView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsLabOwner]

    def post(self, request, report_id):
        report = get_object_or_404(Report, pk=report_id)
        serializer = ReportResultSerializer(data=request.data, many=isinstance(request.data, list))
        serializer.is_valid(raise_exception=True)
        def create_one(data):
            return ReportResult.objects.create(report=report, **data)
        if isinstance(serializer.validated_data, list):
            results = [create_one(item) for item in serializer.validated_data]
        else:
            results = [create_one(serializer.validated_data)]
        out = ReportResultSerializer(results, many=True).data
        return Response(out, status=status.HTTP_201_CREATED)


@login_required
def view_report(request, report_id: int):
    report = get_object_or_404(Report, pk=report_id)
    # Ensure access: lab owner or report patient
    user = request.user
    is_lab_user = hasattr(user, "role") and user.role == getattr(user.__class__.Roles, "LABORATORY")
    is_patient_user = hasattr(user, "role") and user.role == getattr(user.__class__.Roles, "PATIENT")
    owns_report = (is_lab_user and getattr(user, "laboratory", None) == report.sample.appointment.lab) or (
        is_patient_user and user == report.sample.appointment.patient
    )
    if not owns_report:
        return redirect("home")
    patient = report.sample.appointment.patient
    patient_full_name = f"{getattr(patient, 'first_name', '')} {getattr(patient, 'middle_name', '')} {getattr(patient, 'last_name', '')}".strip()
    context = {
        "report": report,
        "results": list(report.results.all()),
        "patient_full_name": patient_full_name,
    }
    return render(request, "lab_work/report_view.html", context)


@login_required
def download_report(request, report_id):
    report = get_object_or_404(Report, pk=report_id)
    # Ensure access: lab owner or report patient
    user = request.user
    is_lab_user = hasattr(user, "role") and user.role == getattr(user.__class__.Roles, "LABORATORY")
    is_patient_user = hasattr(user, "role") and user.role == getattr(user.__class__.Roles, "PATIENT")
    owns_report = (is_lab_user and getattr(user, "laboratory", None) == report.sample.appointment.lab) or (
        is_patient_user and user == report.sample.appointment.patient
    )
    if not owns_report:
        return redirect("home")
    
    # Prepare context
    patient = report.sample.appointment.patient
    patient_full_name = f"{getattr(patient, 'first_name', '')} {getattr(patient, 'middle_name', '')} {getattr(patient, 'last_name', '')}".strip()
    context = {
        "report": report,
        "results": list(report.results.all()),
        "patient_full_name": patient_full_name,
    }
    html = render_to_string("lab_work/report_pdf_template.html", context)
    # Primary: xhtml2pdf (pisa)
    try:
        from xhtml2pdf import pisa
        from io import BytesIO
        output = BytesIO()
        # xhtml2pdf expects a file-like for src
        pisa_status = pisa.CreatePDF(src=html, dest=output, encoding='utf-8')
        if not pisa_status.err:
            pdf_bytes = output.getvalue()
            response = HttpResponse(pdf_bytes, content_type="application/pdf")
            response["Content-Disposition"] = f"attachment; filename=report_{patient_full_name}_{report_id}.pdf"
            return response
    except ImportError:
        # xhtml2pdf not installed, fall through
        pass

    # Fallback: simple PDF via ReportLab (if installed)
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from io import BytesIO

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        p.drawString(100, 750, f"Report ID: {report_id}")
        p.drawString(100, 730, f"Patient: {patient_full_name}")
        p.drawString(100, 710, f"Generated: {report.generated_at}")
        p.drawString(100, 690, "=" * 50)

        y_position = 670
        for result in report.results.all():
            p.drawString(100, y_position, f"Test: {result.test_name}")
            p.drawString(100, y_position - 20, f"Result: {result.result_value}")
            p.drawString(100, y_position - 40, f"Unit: {result.unit}")
            p.drawString(100, y_position - 60, f"Reference: {result.reference_range}")
            y_position -= 100

        p.showPage()
        p.save()

        pdf_bytes = buffer.getvalue()
        buffer.close()

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f"attachment; filename=report_{patient_full_name}_{report_id}.pdf"
        return response
    except Exception:
        # Last resort: return downloadable HTML so the user still gets the content
        response = HttpResponse(html, content_type="text/html; charset=utf-8")
        response["Content-Disposition"] = f"attachment; filename=report_{patient_full_name}_{report_id}.html"
        return response


@login_required
def enter_report_results(request, report_id: int):
    # Only lab owners
    user = request.user
    if not hasattr(user, "role") or user.role != getattr(user.__class__.Roles, "LABORATORY"):
        return redirect("home")
    report = get_object_or_404(Report, pk=report_id)
    queryset = ReportResult.objects.filter(report=report)
    if request.method == "POST":
        formset = build_prefilled_report_result_formset(report, data=request.POST)
        if formset.is_valid():
            instances = formset.save(commit=False)
            for obj in instances:
                obj.report = report
                obj.save()
            # Handle deletions
            for obj in formset.deleted_objects:
                obj.delete()
            # Mark report generated time
            report.generated_at = timezone.now()
            report.save(update_fields=["generated_at"])
            # Mark invoice as paid and ensure amount equals current total
            appt = report.sample.appointment
            try:
                inv = appt.invoice
            except Invoice.DoesNotExist:
                inv = Invoice.objects.create(appointment=appt, amount=appt.total_amount)
            inv.amount = appt.total_amount
            inv.status = Invoice.Status.PAID
            inv.save(update_fields=["amount", "status"])
            
            # Generate AI summary for the report
            generate_report_summary(report)
            
            return redirect("users:lab-dashboard")
    else:
        formset = build_prefilled_report_result_formset(report)
    return render(request, "lab_work/enter_results.html", {"report": report, "formset": formset})


@login_required
def manage_lab_tests(request):
    # Ensure only lab owners can access
    user = request.user
    if not hasattr(user, "role") or user.role != getattr(user.__class__.Roles, "LABORATORY"):
        return redirect("home")
    lab = getattr(user, "laboratory", None)
    if lab is None:
        return redirect("home")

    if request.method == "POST":
        master_test_id = request.POST.get("master_test_id")
        price = request.POST.get("price")
        if master_test_id and price:
            try:
                mt = MasterTest.objects.get(id=master_test_id)
                LabTest.objects.update_or_create(
                    lab=lab,
                    master_test=mt,
                    defaults={"price": price, "is_available": True},
                )
            except MasterTest.DoesNotExist:
                pass
        return redirect("lab_work:manage_lab_tests")

    offered_test_ids = LabTest.objects.filter(lab=lab).values_list("master_test__id", flat=True)
    offered_tests = LabTest.objects.filter(lab=lab).select_related("master_test")
    available_tests = MasterTest.objects.exclude(id__in=offered_test_ids)
    return render(
        request,
        "dashboards/manage_tests.html",
        {
            "offered_tests": offered_tests,
            "available_tests": available_tests,
            "lab": lab,
        },
    )


@login_required
def remove_lab_test(request):
    """Remove a lab test"""
    if request.method != "POST":
        return redirect("lab_work:manage_lab_tests")
    
    # Ensure only lab owners can access
    user = request.user
    if not hasattr(user, "role") or user.role != getattr(user.__class__.Roles, "LABORATORY"):
        return redirect("home")
    
    lab = getattr(user, "laboratory", None)
    if lab is None:
        return redirect("home")
    
    lab_test_id = request.POST.get("lab_test_id")
    if not lab_test_id:
        return redirect("lab_work:manage_lab_tests")
    
    try:
        lab_test = LabTest.objects.get(id=lab_test_id, lab=lab)
        lab_test.delete()
        from django.contrib import messages
        messages.success(request, f"Test '{lab_test.master_test.name}' has been removed successfully!")
    except LabTest.DoesNotExist:
        from django.contrib import messages
        messages.error(request, "Test not found or you don't have permission to remove it.")
    
    return redirect("lab_work:manage_lab_tests")


@login_required
def create_or_open_report(request, sample_id):
    # Only lab owners
    user = request.user
    if not hasattr(user, "role") or user.role != getattr(user.__class__.Roles, "LABORATORY"):
        return redirect("home")
    sample = get_object_or_404(Sample, sample_id=sample_id)
    report, _ = Report.objects.get_or_create(
        sample=sample,
        defaults={
            "report_id": f"RPT-{str(sample.sample_id)[:8]}",
            "generated_at": timezone.now(),
        },
    )
    return redirect("lab_work:enter-results", report_id=report.id)


@login_required
def generate_summary_view(request, report_id):
    """Generate AI summary for a specific report on-demand"""
    report = get_object_or_404(Report, id=report_id)
    
    # Check if user is authorized to view this report
    user = request.user
    is_lab_user = hasattr(user, "role") and user.role == getattr(user.__class__.Roles, "LABORATORY")
    is_patient_user = hasattr(user, "role") and user.role == getattr(user.__class__.Roles, "PATIENT")
    owns_report = (is_lab_user and getattr(user, "laboratory", None) == report.sample.appointment.lab) or (
        is_patient_user and user == report.sample.appointment.patient
    )
    
    if not owns_report:
        messages.error(request, "You don't have permission to view this report.")
        return redirect('users:patient-dashboard')
    
    # Generate summary only if it doesn't already exist
    if not report.summary:
        generate_report_summary(report)
        report.refresh_from_db()  # Refresh to get the new summary
    
    return render(request, 'partials/report_summary.html', {'summary': report.summary})


