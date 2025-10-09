from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from django.views.generic import RedirectView
from users.views import DashboardRedirectView
from lab_work.views import download_report, view_report
from billing.views import download_invoice


urlpatterns = [
    path("", RedirectView.as_view(url="/api/users/login/patient/", permanent=False), name="home"),
    path("api/users/", include("users.urls")),
    path("api/labs/", include("labs.urls")),
    path("api/tests/", include("tests.urls")),
    path("api/appointments/", include("appointments.urls")),
    path("api/lab_work/", include("lab_work.urls")),
    path("api/billing/", include("billing.urls")),
    
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/schema/swagger-ui/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/schema/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    path("admin/", admin.site.urls),
    # Dashboard router
    path("dashboard/", DashboardRedirectView.as_view(), name="dashboard-router"),
    
    # Web download endpoints (outside API namespace)
    path("download/reports/<int:report_id>/", download_report, name="web-report-download"),
    path("download/invoices/<int:invoice_id>/", download_invoice, name="web-invoice-download"),
    
    # Web report viewing endpoint
    path("reports/<int:report_id>/", view_report, name="web-report-view"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


