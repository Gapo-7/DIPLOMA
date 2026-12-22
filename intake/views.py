import json
import uuid

from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.utils.translation import get_language
from django.views.decorators.cache import never_cache
from django.views.generic import FormView, TemplateView

from portal import workflow

from .forms import SalesLeadForm, ServiceCaseForm


class HomeView(TemplateView):
    template_name = "intake/home.html"


# never_cache: кнопка «Назад» откроет новую форму, а не старую с прежним ключом.
@method_decorator(never_cache, name="dispatch")
class RequestFormView(FormView):
    done_url_name = ""

    def form_key(self):
        try:
            return uuid.UUID(self.request.POST.get("form_key", ""))
        except ValueError:
            return uuid.uuid4()

    def get_context_data(self, **kwargs):
        return super().get_context_data(form_key=self.form_key(), **kwargs)

    def form_valid(self, form):
        # Ключ зависит от открытой формы и её содержимого. Двойной клик или
        # обновление страницы дают тот же ключ, исправленная заявка — новый.
        content = json.dumps(form.cleaned_data, sort_keys=True, default=str)
        request = form.instance
        request.submission_key = uuid.uuid5(self.form_key(), content)
        request.language = get_language()
        request.consented_at = timezone.now()
        try:
            with transaction.atomic():
                workflow.event(form.save(), None, "Заявка получена")
        except IntegrityError:
            # Ошибка не из-за повтора — пусть останется видимой.
            if not type(request).objects.filter(
                submission_key=request.submission_key
            ).exists():
                raise
        return redirect(self.done_url_name, key=request.submission_key)


class SalesLeadView(RequestFormView):
    form_class = SalesLeadForm
    template_name = "intake/sales_form.html"
    done_url_name = "sales-done"


class ServiceCaseView(RequestFormView):
    form_class = ServiceCaseForm
    template_name = "intake/service_form.html"
    done_url_name = "service-done"


@never_cache
def done(request, key, model):
    """Подтверждение показывает только номер: ссылка не раскрывает контакты."""
    saved = get_object_or_404(model, submission_key=key)
    return render(request, "intake/done.html", {"number": saved.number})
