from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("", RedirectView.as_view(url="/ru/")),
    path("admin/", admin.site.urls),
]
urlpatterns += i18n_patterns(path("", include("intake.urls")))
