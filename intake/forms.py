import re

from django import forms
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from portal.models import SalesLead, ServiceCase

# Модели CRM подписаны по-русски, поэтому подписи для сайта переводим здесь.
CUSTOMER_TYPES = [
    (SalesLead.CustomerType.INDIVIDUAL, _("Физлицо")),
    (SalesLead.CustomerType.COMPANY, _("Организация")),
]
SERVICE_TYPES = [
    (ServiceCase.ServiceType.CLEANING, _("Чистка котла и теплообменника")),
    (ServiceCase.ServiceType.MAINTENANCE, _("Техническое обслуживание")),
    (ServiceCase.ServiceType.BOILER_REPAIR, _("Диагностика и ремонт котла")),
    (ServiceCase.ServiceType.BURNER_REPAIR, _("Ремонт горелочного устройства")),
    (ServiceCase.ServiceType.BURNER_TUNING, _("Регулировка и настройка горелки")),
    (ServiceCase.ServiceType.COMMISSIONING, _("Пусконаладочные работы (ПНР)")),
    (ServiceCase.ServiceType.CONTRACT, _("Договорное обслуживание")),
]
LONG_TEXT = 5000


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


def long_text(label, rows, placeholder="", **kwargs):
    attrs = {"rows": rows, "placeholder": placeholder}
    return forms.CharField(
        label=label, max_length=LONG_TEXT, widget=forms.Textarea(attrs=attrs), **kwargs
    )


class PublicRequestForm(forms.ModelForm):
    consent = forms.BooleanField(
        label=_("Я согласен(на) на обработку персональных данных"),
        error_messages={"required": _("Без согласия мы не можем принять заявку.")},
    )
    customer_type = forms.ChoiceField(
        label=_("Тип клиента"), choices=CUSTOMER_TYPES, widget=forms.RadioSelect,
        initial=SalesLead.CustomerType.INDIVIDUAL,
    )
    city = forms.CharField(
        label=_("Город"), max_length=100,
        widget=forms.TextInput(attrs={"list": "cities-list"}),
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
    "organization": forms.TextInput(attrs={"autocomplete": "organization"}),
    "name": forms.TextInput(attrs={"autocomplete": "name"}),
    "email": forms.EmailInput(attrs={"autocomplete": "email"}),
}
CONTACT_LABELS = {
    "organization": _("Компания"),
    "name": _("Контактное лицо"),
    "email": "Email",
}


class SalesLeadForm(PublicRequestForm):
    items_text = long_text(
        _("Список товаров"),
        rows=5,
        placeholder=_("Каждая позиция с новой строки"),
        help_text=_("Пример: «горелка газовая – 1 шт.», «насос циркуляционный – 2 шт.»"),
    )
    comment = long_text(_("Комментарий"), rows=3, required=False)

    class Meta:
        model = SalesLead
        fields = ["items_text", "allow_analogs", "comment", *CONTACT_FIELDS]
        widgets = CONTACT_WIDGETS
        labels = {**CONTACT_LABELS, "allow_analogs": _("Допустимы аналоги")}


class ServiceCaseForm(PublicRequestForm):
    service_type = forms.ChoiceField(
        label=_("Вид работ"), choices=[("", _("Выберите вид работ")), *SERVICE_TYPES]
    )
    description = long_text(
        _("Описание задачи"),
        rows=5,
        placeholder=_("Опишите, что необходимо сделать или какая неисправность"),
    )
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
            "preferred_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }
        labels = {
            **CONTACT_LABELS,
            "address": _("Адрес объекта"),
            "equipment_model": _("Модель оборудования"),
            "preferred_date": _("Желаемая дата"),
        }
        help_texts = {
            "preferred_date": _("Это пожелание: дату выезда согласуем с вами."),
        }
        error_messages = {
            "preferred_date": {"invalid": _("Проверьте дату.")},
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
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
