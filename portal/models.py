import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models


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


class Case(models.Model):
    class Kind(models.TextChoices):
        SALES = "sales", "Продажа"
        REPAIR = "repair", "Ремонт"

    class State(models.TextChoices):
        NEW = "new", "Новая"
        CONTACTED = "contacted", "Связались"
        QUOTED = "quoted", "Предложение отправлено"
        WON = "won", "Продажа завершена"
        LOST = "lost", "Продажа не состоялась"
        TRIAGED = "triaged", "Принята в работу"
        SCHEDULED = "scheduled", "Выезд запланирован"
        EN_ROUTE = "en_route", "Мастер в пути"
        ON_SITE = "on_site", "Мастер на месте"
        COMPLETED = "completed", "Ремонт закрыт"
        CANCELLED = "cancelled", "Отменена"

    class Priority(models.TextChoices):
        NORMAL = "normal", "Обычный"
        HIGH = "high", "Высокий"
        URGENT = "urgent", "Срочный"

    kind = models.CharField(max_length=10, choices=Kind.choices)
    status = models.CharField(max_length=15, choices=State.choices, default=State.NEW)
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.NORMAL)
    customer = models.CharField(max_length=100)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    equipment = models.CharField(max_length=150, blank=True)
    details = models.TextField(blank=True)
    address = models.CharField(max_length=250, blank=True)
    language = models.CharField(max_length=2, choices=[("ru", "Русский"), ("kk", "Қазақша")])
    product = models.ForeignKey(Product, null=True, blank=True, on_delete=models.SET_NULL)
    service = models.ForeignKey(Service, null=True, blank=True, on_delete=models.SET_NULL)
    manager = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="cases")
    next_action = models.CharField(max_length=200, blank=True)
    outcome = models.TextField(blank=True)
    receipt = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]
        indexes = [models.Index(fields=["kind", "status"]), models.Index(fields=["manager", "status"])]

    @property
    def number(self):
        return f"AL-{self.pk:05d}"

    @property
    def is_closed(self):
        return self.status in {self.State.WON, self.State.LOST, self.State.COMPLETED, self.State.CANCELLED}

    def __str__(self):
        return self.number


class Visit(models.Model):
    class Status(models.TextChoices):
        BOOKED = "booked", "Запланирован"
        EN_ROUTE = "en_route", "В пути"
        ON_SITE = "on_site", "На месте"
        COMPLETED = "completed", "Завершён"
        CANCELLED = "cancelled", "Отменён"
        RESCHEDULED = "rescheduled", "Перенесён"

    case = models.ForeignKey(Case, on_delete=models.PROTECT, related_name="visits")
    technician = models.ForeignKey(Technician, on_delete=models.PROTECT, related_name="visits")
    starts_at = models.DateTimeField(db_index=True)
    duration = models.PositiveSmallIntegerField()
    status = models.CharField(max_length=15, choices=Status.choices, default=Status.BOOKED)

    class Meta:
        ordering = ["-starts_at", "-pk"]
        constraints = [models.UniqueConstraint(fields=["case"], condition=models.Q(status__in=["booked", "en_route", "on_site"]), name="one_live_visit_per_case")]

    @property
    def ends_at(self):
        return self.starts_at + timedelta(minutes=self.duration)


class Event(models.Model):
    case = models.ForeignKey(Case, on_delete=models.PROTECT, related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    actor_name = models.CharField(max_length=150, blank=True)
    title = models.CharField(max_length=120)
    detail = models.TextField(blank=True)
    reported_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at", "pk"]
