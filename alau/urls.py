from django.contrib import admin
from django.contrib.auth import views as auth
from django.urls import path

from portal import views

urlpatterns = [
    path("crm/", views.dashboard, name="dashboard"),
    path("crm/login/", views.StaffLogin.as_view(), name="staff_login"),
    path("crm/logout/", auth.LogoutView.as_view(), name="staff_logout"),
    path("crm/cases/<int:pk>/", views.case_detail, name="case_detail"),
    path("crm/settings/", admin.site.urls),
]
