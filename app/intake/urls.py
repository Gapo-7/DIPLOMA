from django.urls import path

from . import views
from .models import SalesLead, ServiceCase

urlpatterns = [
    path("", views.HomeView.as_view(), name="home"),
    path("request-quote/", views.SalesLeadView.as_view(), name="sales-request"),
    path(
        "request-quote/done/<uuid:key>/",
        views.done,
        {"model": SalesLead},
        name="sales-done",
    ),
    path("service-request/", views.ServiceCaseView.as_view(), name="service-request"),
    path(
        "service-request/done/<uuid:key>/",
        views.done,
        {"model": ServiceCase},
        name="service-done",
    ),
]
