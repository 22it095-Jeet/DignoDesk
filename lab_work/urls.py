from django.urls import path
from .views import UpdateSampleStatusView, AddReportResultsView, view_report, download_report, enter_report_results, manage_lab_tests, create_or_open_report, remove_lab_test, generate_summary_view


app_name = "lab_work"

urlpatterns = [
    path("samples/<uuid:sample_id>/status/", UpdateSampleStatusView.as_view(), name="sample-status"),
    path("reports/<int:report_id>/results/", AddReportResultsView.as_view(), name="report-results"),
    path("reports/<int:report_id>/view/", view_report, name="report-view"),
    path("reports/<int:report_id>/download/", download_report, name="report-download"),
    path("lab/reports/<int:report_id>/enter-results/", enter_report_results, name="enter-results"),
    path("samples/<uuid:sample_id>/report/", create_or_open_report, name="create-or-open-report"),
    path("dashboard/lab/manage-tests/", manage_lab_tests, name="manage_lab_tests"),
    path("dashboard/lab/remove-test/", remove_lab_test, name="remove_lab_test"),
    path("reports/<int:report_id>/get-summary/", generate_summary_view, name="get_report_summary"),
]


