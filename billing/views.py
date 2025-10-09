from rest_framework import generics, permissions
from .models import Invoice
from .serializers import InvoiceSerializer
from users.permissions import IsPatientUser
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404
from django.http import HttpResponse
from django.template.loader import render_to_string
from decimal import Decimal


class MyInvoicesView(generics.ListAPIView):
    serializer_class = InvoiceSerializer
    permission_classes = [permissions.IsAuthenticated, IsPatientUser]

    def get_queryset(self):
        return Invoice.objects.filter(appointment__patient=self.request.user).order_by("-issued_at")


@login_required
def view_my_invoices(request):
    if getattr(request.user, "role", None) != request.user.Roles.PATIENT:
        return render(request, "billing/my_invoices.html", {"invoices": []})
    invoices = Invoice.objects.filter(appointment__patient=request.user).order_by("-issued_at")
    return render(request, "billing/my_invoices.html", {"invoices": invoices})


@login_required
def download_invoice(request, invoice_id: int):
    invoice = get_object_or_404(Invoice, pk=invoice_id)
    # Ensure ownership
    if invoice.appointment.patient != request.user and getattr(request.user, "laboratory", None) != invoice.appointment.lab:
        return render(request, "billing/my_invoices.html", {"invoices": []})
    appt = invoice.appointment
    tests = list(appt.tests.select_related("master_test").all())
    # Compute total from tests to avoid stale 0 values
    total = sum([t.price for t in tests], start=Decimal("0"))
    # If appointment total_amount is wrong, use computed value
    context = {
        "invoice": invoice,
        "appointment": appt,
        "tests": tests,
        "total": total,
    }
    html = render_to_string("billing/invoice_pdf.html", context)
    # Primary: xhtml2pdf
    try:
        from xhtml2pdf import pisa
        from io import BytesIO
        output = BytesIO()
        pisa_status = pisa.CreatePDF(src=html, dest=output, encoding='utf-8')
        if not pisa_status.err:
            pdf_bytes = output.getvalue()
            response = HttpResponse(pdf_bytes, content_type="application/pdf")
            response["Content-Disposition"] = f"attachment; filename=invoice_{invoice.id}.pdf"
            return response
    except ImportError:
        # xhtml2pdf not installed, fall through
        pass

    # Fallback: ReportLab simple PDF
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from io import BytesIO

        buffer = BytesIO()
        p = canvas.Canvas(buffer, pagesize=letter)
        p.drawString(100, 750, f"Invoice ID: {invoice.id}")
        p.drawString(100, 730, f"Appointment: {appt.id}")
        p.drawString(100, 710, f"Patient: {appt.patient.get_full_name()}")
        p.drawString(100, 690, f"Lab: {appt.lab.name}")
        p.drawString(100, 670, f"Date: {invoice.issued_at}")
        p.drawString(100, 650, f"Status: {invoice.status}")
        p.drawString(100, 630, "=" * 50)

        y_position = 610
        for test in tests:
            p.drawString(100, y_position, f"Test: {test.master_test.name}")
            p.drawString(100, y_position - 20, f"Price: ₹{test.price}")
            y_position -= 40

        p.drawString(100, y_position - 20, f"Total: ₹{total}")
        p.showPage()
        p.save()

        pdf_bytes = buffer.getvalue()
        buffer.close()

        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = f"attachment; filename=invoice_{appt.patient.get_full_name()}_{invoice.id}.pdf"
        return response
    except Exception:
        # Last resort: return downloadable HTML
        response = HttpResponse(html, content_type="text/html; charset=utf-8")
        response["Content-Disposition"] = f"attachment; filename=invoice_{invoice.id}.html"
        return response


