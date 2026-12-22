import uuid

from django.db import models
from django.utils.translation import gettext_lazy as _


class CustomerType(models.TextChoices):
    INDIVIDUAL = "individual", _("Физлицо")
    COMPANY = "company", _("Организация")


class ServiceType(models.TextChoices):
    CLEANING = "cleaning", _("Чистка котла и теплообменника")
    MAINTENANCE = "maintenance", _("Техническое обслуживание")
    BOILER_REPAIR = "boiler_repair", _("Диагностика и ремонт котла")
    BURNER_REPAIR = "burner_repair", _("Ремонт горелочного устройства")
    BURNER_TUNING = "burner_tuning", _("Регулировка и настройка горелки")
    COMMISSIONING = "commissioning", _("Пусконаладочные работы (ПНР)")
    CONTRACT = "contract", _("Договорное обслуживание")


class PublicRequest(models.Model):
    """Общие данные обращения с сайта. Этапы и история появятся в ALAU-9/11/12."""

    number_prefix = ""

    # Одна открытая форма — один ключ: база не даст сохранить её дважды.
    submission_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField("получена", auto_now_add=True)
    language = models.CharField("язык формы", max_length=2)
    customer_type = models.CharField(
        _("Тип клиента"),
        max_length=10,
        choices=CustomerType.choices,
        default=CustomerType.INDIVIDUAL,
    )
    organization = models.CharField(_("Компания"), max_length=200, blank=True)
    name = models.CharField(_("Контактное лицо"), max_length=120)
    phone = models.CharField(_("Телефон"), max_length=20)
    email = models.EmailField("Email", blank=True)
    city = models.CharField(_("Город"), max_length=100)
    consented_at = models.DateTimeField("согласие на обработку данных")

    class Meta:
        abstract = True
        ordering = ["-created_at", "-pk"]

    @property
    def number(self):
        return f"{self.number_prefix}-{self.pk:06d}"

    def __str__(self):
        return self.number


class SalesLead(PublicRequest):
    number_prefix = "S"

    items_text = models.TextField(_("Список товаров"), max_length=5000)
    allow_analogs = models.BooleanField(_("Допустимы аналоги"), default=False)
    comment = models.TextField(_("Комментарий"), max_length=5000, blank=True)

    class Meta(PublicRequest.Meta):
        verbose_name = "заявка на продажу"
        verbose_name_plural = "заявки на продажу"


class ServiceCase(PublicRequest):
    number_prefix = "R"

    service_type = models.CharField(
        _("Вид работ"), max_length=20, choices=ServiceType.choices
    )
    address = models.CharField(_("Адрес объекта"), max_length=300)
    equipment_model = models.CharField(
        _("Модель оборудования"), max_length=200, blank=True
    )
    description = models.TextField(_("Описание задачи"), max_length=5000)
    preferred_date = models.DateField(_("Желаемая дата"), null=True, blank=True)

    class Meta(PublicRequest.Meta):
        verbose_name = "заявка на ремонт"
        verbose_name_plural = "заявки на ремонт"
