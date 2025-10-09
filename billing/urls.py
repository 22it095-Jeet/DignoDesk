from django.urls import path
from .views import MyInvoicesView, view_my_invoices, download_invoice


app_name = "billing"

urlpatterns = [
    path("invoices/my-invoices/", MyInvoicesView.as_view(), name="my-invoices"),
    path("web/invoices/", view_my_invoices, name="my-invoices-web"),
    path("web/invoices/<int:invoice_id>/download/", download_invoice, name="invoice-download"),
]


