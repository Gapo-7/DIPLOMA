import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.urls import reverse


class TranslatedEntry(models.Model):
    slug = models.SlugField(unique=True)
    name_ru = models.CharField("Название (RU)", max_length=150)
    name_kk = models.CharField("Атауы (KK)", max_length=150)
    description_ru = models.TextField("Описание (RU)", blank=True)
    description_kk = models.TextField("Сипаттама (KK)", blank=True)
    image = models.CharField("Имя файла изображения", max_length=80, blank=True)
    active = models.BooleanField("Опубликовано", default=True)
    rank = models.PositiveSmallIntegerField("Порядок", default=10)

    class Meta:
        abstract = True
        ordering = ["rank", "pk"]

    def __str__(self):
        return self.name_ru


class Category(TranslatedEntry):
    class Meta(TranslatedEntry.Meta):
        verbose_name = "категория"
        verbose_name_plural = "Категории"


class Product(TranslatedEntry):
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products", verbose_name="Категория")
    sku = models.CharField("Артикул", max_length=40, unique=True)
    specification_ru = models.CharField("Параметры (RU)", max_length=200, blank=True)
    specification_kk = models.CharField("Параметрлер (KK)", max_length=200, blank=True)

    class Meta(TranslatedEntry.Meta):
        verbose_name = "товар"
        verbose_name_plural = "Товары"


class Service(TranslatedEntry):
    class Meta(TranslatedEntry.Meta):
        verbose_name = "услуга"
        verbose_name_plural = "Услуги"


class Technician(models.Model):
    name = models.CharField("ФИО", max_length=100)
    specialty = models.CharField("Специализация", max_length=100, blank=True)
    active = models.BooleanField("Доступен для назначения", default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "мастер"
        verbose_name_plural = "Мастера"

    def __str__(self):
        return self.name


class Request(models.Model):
    """Fields shared by both request tables. It has no table of its own."""

    class Priority(models.TextChoices):
        NORMAL = "normal", "Обычный"
        HIGH = "high", "Высокий"
        URGENT = "urgent", "Срочный"

    class CustomerType(models.TextChoices):
        INDIVIDUAL = "individual", "Физлицо"
        COMPANY = "company", "Организация"

    number_prefix = ""
    closed_states = ()

    submission_key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    priority = models.CharField("Приоритет", max_length=10, choices=Priority.choices, default=Priority.NORMAL)
    customer_type = models.CharField("Тип клиента", max_length=10, choices=CustomerType.choices, default=CustomerType.INDIVIDUAL)
    organization = models.CharField("Компания", max_length=200, blank=True)
    name = models.CharField("Контактное лицо", max_length=120)
    phone = models.CharField("Телефон", max_length=30)
    email = models.EmailField("Email", blank=True)
    city = models.CharField("Город", max_length=100, blank=True)
    language = models.CharField("Язык", max_length=2, choices=[("ru", "Русский"), ("kk", "Қазақша")])
    consented_at = models.DateTimeField("Согласие на обработку данных", null=True, blank=True)
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="%(class)s_set", verbose_name="Ответственный")
    next_action = models.CharField("Следующее действие", max_length=200, blank=True)
    outcome = models.TextField("Итог", blank=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["manager", "status"])]

    @property
    def number(self):
        return f"{self.number_prefix}-{self.pk:06d}"

    @property
    def is_closed(self):
        return self.status in self.closed_states

    def __str__(self):
        return self.number


class SalesLead(Request):
    class State(models.TextChoices):
        NEW = "new", "Новая"
        CONTACTED = "contacted", "Связались"
        QUOTED = "quoted", "Предложение отправлено"
        WON = "won", "Продажа завершена"
        LOST = "lost", "Продажа не состоялась"

    number_prefix = "S"
    closed_states = (State.WON, State.LOST)

    status = models.CharField("Статус", max_length=15, choices=State.choices, default=State.NEW)
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL, verbose_name="Товар")
    items_text = models.TextField("Список товаров", blank=True)
    allow_analogs = models.BooleanField("Допустимы аналоги", default=False)
    comment = models.TextField("Комментарий", blank=True)

    class Meta(Request.Meta):
        verbose_name = "заявка на продажу"
        verbose_name_plural = "Заявки на продажу"

    def get_absolute_url(self):
        return reverse("sales_lead", args=[self.pk])


class ServiceCase(Request):
    class State(models.TextChoices):
        NEW = "new", "Новая"
        TRIAGED = "triaged", "Принята в работу"
        SCHEDULED = "scheduled", "Выезд запланирован"
        EN_ROUTE = "en_route", "Мастер в пути"
        ON_SITE = "on_site", "Мастер на месте"
        COMPLETED = "completed", "Ремонт закрыт"
        CANCELLED = "cancelled", "Отменена"

    class ServiceType(models.TextChoices):
        CLEANING = "cleaning", "Чистка котла и теплообменника"
        MAINTENANCE = "maintenance", "Техническое обслуживание"
        BOILER_REPAIR = "boiler_repair", "Диагностика и ремонт котла"
        BURNER_REPAIR = "burner_repair", "Ремонт горелочного устройства"
        BURNER_TUNING = "burner_tuning", "Регулировка и настройка горелки"
        COMMISSIONING = "commissioning", "Пусконаладочные работы (ПНР)"
        CONTRACT = "contract", "Договорное обслуживание"

    number_prefix = "R"
    closed_states = (State.COMPLETED, State.CANCELLED)

    status = models.CharField("Статус", max_length=15, choices=State.choices, default=State.NEW)
    service_type = models.CharField("Вид работ", max_length=20, choices=ServiceType.choices)
    address = models.CharField("Адрес объекта", max_length=300)
    equipment_model = models.CharField("Модель оборудования", max_length=200, blank=True)
    description = models.TextField("Описание задачи")
    preferred_date = models.DateField("Желаемая дата", null=True, blank=True)

    class Meta(Request.Meta):
        verbose_name = "заявка на ремонт"
        verbose_name_plural = "Заявки на ремонт"

    def get_absolute_url(self):
        return reverse("service_case", args=[self.pk])


class Visit(models.Model):
    class Status(models.TextChoices):
        BOOKED = "booked", "Запланирован"
        EN_ROUTE = "en_route", "В пути"
        ON_SITE = "on_site", "На месте"
        COMPLETED = "completed", "Завершён"
        CANCELLED = "cancelled", "Отменён"
        RESCHEDULED = "rescheduled", "Перенесён"

    service_case = models.ForeignKey(ServiceCase, on_delete=models.PROTECT, related_name="visits")
    technician = models.ForeignKey(Technician, on_delete=models.PROTECT, related_name="visits")
    starts_at = models.DateTimeField(db_index=True)
    duration = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.BOOKED)

    class Meta:
        ordering = ["-starts_at", "-pk"]
        constraints = [models.UniqueConstraint(fields=["service_case"], condition=models.Q(status__in=["booked", "en_route", "on_site"]), name="one_live_visit_per_case")]

    @property
    def ends_at(self):
        return self.starts_at + timedelta(minutes=self.duration)


class Event(models.Model):
    """One history record. It belongs either to a sale or to a repair."""
    sales_lead = models.ForeignKey(SalesLead, null=True, blank=True, on_delete=models.PROTECT, related_name="events")
    service_case = models.ForeignKey(ServiceCase, null=True, blank=True, on_delete=models.PROTECT, related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    actor_name = models.CharField(max_length=150, blank=True)
    title = models.CharField(max_length=120)
    detail = models.TextField(blank=True)
    reported_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]
        constraints = [models.CheckConstraint(
            condition=models.Q(sales_lead__isnull=False, service_case__isnull=True)
            | models.Q(sales_lead__isnull=True, service_case__isnull=False),
            name="event_has_one_request",
        )]
