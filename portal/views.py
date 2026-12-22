from functools import wraps

from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied, ValidationError
from django.shortcuts import get_object_or_404, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_GET

from . import workflow
from .models import SalesLead, ServiceCase


class StaffAuthentication(AuthenticationForm):
    def confirm_login_allowed(self, user):
        super().confirm_login_allowed(user)
        if not user.is_superuser and not workflow.is_manager(user):
            raise ValidationError("Этот аккаунт не имеет доступа к CRM.")


class StaffLogin(LoginView):
    template_name = "crm/login.html"
    authentication_form = StaffAuthentication
    redirect_authenticated_user = True


def staff_required(view):
    @never_cache
    @login_required
    @wraps(view)
    def inner(request, *args, **kwargs):
        if not (request.user.is_superuser or workflow.is_manager(request.user)):
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return inner


@staff_required
@require_GET
def dashboard(request):
    return render(request, "crm/dashboard.html", {"tables": [
        (title, workflow.scoped(model, request.user).select_related("manager")[:50])
        for title, model in (("Продажи", SalesLead), ("Ремонт", ServiceCase))
    ]})


@staff_required
@require_GET
def request_detail(request, pk, model):
    item = get_object_or_404(workflow.scoped(model, request.user).select_related("manager"), pk=pk)
    return render(request, "crm/request.html", {"item": item, "events": item.events.all()})
