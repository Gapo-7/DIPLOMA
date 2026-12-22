import re

from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from .models import SalesLead, ServiceCase, ServiceType


def normalize_phone(value):
    """Приводит номер к виду +77011234567; для непохожего на телефон — None."""
    if not re.fullmatch(r"\+?[\d\s()\-]+", value):
        return None
    digits = re.sub(r"\D", "", value)
    if not value.startswith("+"):
        if len(digits) == 10:
            digits = "7" + digits
        elif len(digits) == 11 and digits[0] == "8":
            digits = "7" + digits[1:]
    return f"+{digits}" if 11 <= len(digits) <= 15 else None


class PublicRequestForm(forms.ModelForm):
    consent = forms.BooleanField(
        label=_("Я согласен(на) на обработку персональных данных"),
        error_messages={"required": _("Без согласия мы не можем принять заявку.")},
    )
    # Запас под пробелы и скобки; в базу попадает уже нормализованный номер.
    phone = forms.CharField(
        label=_("Телефон"),
        max_length=40,
        widget=forms.TextInput(
            attrs={
                "type": "tel",
                "autocomplete": "tel",
                "placeholder": "+7 (7__) ___-__-__",
            }
        ),
    )
    # Ловушка для ботов: человек это поле не видит.
    website = forms.CharField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name != "consent":
                field.error_messages["required"] = _("Заполните это поле.")
        self.fields["email"].error_messages["invalid"] = _("Проверьте адрес почты.")

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data["phone"])
        if phone is None:
            raise forms.ValidationError(
                _("Укажите номер полностью, например +7 701 123-45-67.")
            )
        return phone

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("website"):
            raise forms.ValidationError(_("Не удалось отправить заявку."))
        return cleaned


# Порядок полей совпадает с порядком на странице: по нему строится список ошибок.
CONTACT_FIELDS = ["customer_type", "organization", "name", "phone", "email", "city"]
CONTACT_WIDGETS = {
    "customer_type": forms.RadioSelect,
    "organization": forms.TextInput(attrs={"autocomplete": "organization"}),
    "name": forms.TextInput(attrs={"autocomplete": "name"}),
    "email": forms.EmailInput(attrs={"autocomplete": "email"}),
    "city": forms.TextInput(attrs={"list": "cities-list"}),
}


class SalesLeadForm(PublicRequestForm):
    class Meta:
        model = SalesLead
        fields = ["items_text", "allow_analogs", "comment", *CONTACT_FIELDS]
        widgets = {
            **CONTACT_WIDGETS,
            "items_text": forms.Textarea(
                attrs={"rows": 5, "placeholder": _("Каждая позиция с новой строки")}
            ),
            "comment": forms.Textarea(attrs={"rows": 3}),
        }
        help_texts = {
            "items_text": _(
                "Пример: «горелка газовая – 1 шт.», «насос циркуляционный – 2 шт.»"
            ),
        }


class ServiceCaseForm(PublicRequestForm):
    unknown_model = forms.BooleanField(label=_("Не знаю модель"), required=False)

    class Meta:
        model = ServiceCase
        fields = [
            "service_type",
            "description",
            "equipment_model",
            "preferred_date",
            "address",
            *CONTACT_FIELDS,
        ]
        widgets = {
            **CONTACT_WIDGETS,
            "address": forms.TextInput(attrs={"autocomplete": "street-address"}),
            "equipment_model": forms.TextInput(
                attrs={"placeholder": _("Например, Buderus Logano")}
            ),
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": _(
                        "Опишите, что необходимо сделать или какая неисправность"
                    )
                }
            ),
            "preferred_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }
        help_texts = {
            "preferred_date": _("Это пожелание: дату выезда согласуем с вами."),
        }
        error_messages = {
            "preferred_date": {"invalid": _("Проверьте дату.")},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["service_type"].choices = [
            ("", _("Выберите вид работ")),
            *ServiceType.choices,
        ]
        self.fields["unknown_model"].widget.attrs["data-disable-target"] = self[
            "equipment_model"
        ].auto_id

    def clean_preferred_date(self):
        date = self.cleaned_data["preferred_date"]
        if date and date < timezone.localdate():
            raise forms.ValidationError(_("Выберите сегодняшнюю или будущую дату."))
        return date

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("unknown_model"):
            cleaned["equipment_model"] = ""
        elif "equipment_model" in cleaned and not cleaned["equipment_model"]:
            self.add_error(
                "equipment_model",
                _("Укажите модель или отметьте «Не знаю модель»."),
            )
        return cleaned
