from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import include, path
from django.views.generic import RedirectView

from portal import views
from portal.models import SalesLead, ServiceCase

urlpatterns = [
    path("", RedirectView.as_view(url="/ru/")),
    path("crm/", views.dashboard, name="dashboard"),
    path("crm/login/", views.StaffLogin.as_view(), name="staff_login"),
    path("crm/logout/", auth.LogoutView.as_view(), name="staff_logout"),
    path("crm/sales/<int:pk>/", views.request_detail, {"model": SalesLead}, name="sales_lead"),
    path("crm/service/<int:pk>/", views.request_detail, {"model": ServiceCase}, name="service_case"),
    path("crm/settings/", admin.site.urls),
]
urlpatterns += i18n_patterns(path("", include("intake.urls")))
