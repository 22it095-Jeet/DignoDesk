from django.urls import path

from .views import PublicLabListView, MyLabDashboardAPIView, LabAnalyticsAPIView, search_labs


app_name = "labs"

urlpatterns: list = [
    path("", PublicLabListView.as_view(), name="public-list"),
    path("my-dashboard/", MyLabDashboardAPIView.as_view(), name="my-dashboard"),
    path("my-dashboard/analytics/", LabAnalyticsAPIView.as_view(), name="analytics"),
    path("search/", search_labs, name="search_labs"),
]


