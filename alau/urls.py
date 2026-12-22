from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path

from portal import views
from portal.models import SalesLead, ServiceCase

urlpatterns = [
    path("crm/", views.dashboard, name="dashboard"),
    path("crm/login/", views.StaffLogin.as_view(), name="staff_login"),
    path("crm/logout/", auth.LogoutView.as_view(), name="staff_logout"),
    path("crm/sales/<int:pk>/", views.request_detail, {"model": SalesLead}, name="sales_lead"),
    path("crm/service/<int:pk>/", views.request_detail, {"model": ServiceCase}, name="service_case"),
    path("crm/settings/", admin.site.urls),
]
