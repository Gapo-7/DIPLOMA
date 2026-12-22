from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.utils import timezone

from . import workflow
from .models import Category, Event, Product, SalesLead, ServiceCase, Technician, Visit

User = get_user_model()


class DataAndRolesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        group = Group.objects.get(name="Managers")
        cls.manager = User.objects.create_user("manager")
        cls.other = User.objects.create_user("other")
        group.user_set.add(cls.manager, cls.other)
        cls.admin = User.objects.create_superuser("admin")
        cls.visitor = User.objects.create_user("visitor")

    contact = {"name": "Тестовый клиент", "phone": "+7 700 000 00 00", "language": "ru"}

    def lead(self, **fields):
        return SalesLead.objects.create(**self.contact, items_text="Насос", **fields)

    def case(self, **fields):
        return ServiceCase.objects.create(
            **self.contact, service_type="boiler_repair", address="Тестовая улица, 1",
            description="Котёл не запускается", **fields)

    def move(self, item, user, target, **data):
        workflow.transition(type(item), item.pk, user, target, **data)
        item.refresh_from_db()

    def test_anonymous_and_ordinary_users_cannot_open_crm(self):
        urls = ("/crm/", self.lead().get_absolute_url(), self.case().get_absolute_url())
        for url in urls:
            self.assertRedirects(self.client.get(url), f"/crm/login/?next={url}")
        self.assertEqual(self.client.get("/crm/settings/").status_code, 302)
        self.client.force_login(self.visitor)
        for url in urls:
            self.assertEqual(self.client.get(url).status_code, 403)

    def test_manager_sees_own_and_free_requests_admin_sees_all(self):
        for create in (self.lead, self.case):
            own, free, foreign = create(manager=self.manager), create(), create(manager=self.other)
            with self.subTest(table=type(own).__name__):
                self.client.force_login(self.manager)
                page = self.client.get("/crm/")
                self.assertContains(page, own.number)
                self.assertContains(page, free.number)
                self.assertNotContains(page, foreign.number)
                self.assertEqual(self.client.get(foreign.get_absolute_url()).status_code, 404)
                self.assertEqual(self.client.get("/crm/settings/").status_code, 302)
                self.client.force_login(self.admin)
                self.assertContains(self.client.get("/crm/"), foreign.number)
                self.assertEqual(self.client.get(foreign.get_absolute_url()).status_code, 200)
                self.assertEqual(self.client.get("/crm/settings/").status_code, 200)

    def test_sale_keeps_full_history(self):
        lead = self.lead(manager=self.manager)
        workflow.event(lead, None, "Заявка получена")
        self.move(lead, self.manager, "contacted", note="Позвонили")
        self.move(lead, self.manager, "quoted")
        self.move(lead, self.manager, "won", note="Оплачено")
        self.assertEqual((lead.status, lead.outcome), ("won", "Оплачено"))
        self.assertEqual(list(lead.events.values_list("title", "actor_name")), [
            ("Заявка получена", ""), ("Новая → Связались", "manager"),
            ("Связались → Предложение отправлено", "manager"),
            ("Предложение отправлено → Продажа завершена", "manager"),
        ])
        self.client.force_login(self.manager)
        self.assertContains(self.client.get(lead.get_absolute_url()), "Новая → Связались")

    def test_repair_moves_together_with_visit(self):
        case = self.case(manager=self.manager)
        self.move(case, self.manager, "triaged")
        visit = Visit.objects.create(
            service_case=case, technician=Technician.objects.create(name="Тестовый мастер"),
            starts_at=timezone.now(), duration=60)
        ServiceCase.objects.filter(pk=case.pk).update(status="scheduled")
        for target, note in (("en_route", ""), ("on_site", ""), ("completed", "Заменили насос")):
            self.move(case, self.manager, target, note=note)
            visit.refresh_from_db()
            self.assertEqual((case.status, visit.status), (target, target))
        self.assertEqual((case.outcome, case.events.count()), ("Заменили насос", 4))

    def test_closing_requires_outcome(self):
        repair = self.case(manager=self.manager)
        visit = Visit.objects.create(
            service_case=repair, technician=Technician.objects.create(name="Тестовый мастер"),
            starts_at=timezone.now(), duration=60, status="on_site")
        ServiceCase.objects.filter(pk=repair.pk).update(status="on_site")
        sale = self.lead(manager=self.manager, status="quoted")
        for item, targets in ((repair, ("completed", "cancelled")), (sale, ("won", "lost"))):
            before = "quoted" if item is sale else "on_site"
            for target in targets:
                for note in ("", "   "):
                    with self.subTest(target=target, note=note), self.assertRaises(ValidationError):
                        self.move(item, self.manager, target, note=note)
            item.refresh_from_db()
            self.assertEqual((item.status, item.events.count()), (before, 0))
        visit.refresh_from_db()
        self.assertEqual(visit.status, "on_site")

    def test_history_cannot_be_lost_with_request_or_user(self):
        lead, case = self.lead(manager=self.other), self.case(manager=self.other)
        self.move(lead, self.other, "contacted")
        self.move(case, self.other, "triaged")
        for item in (lead, case):
            with self.assertRaises(ProtectedError):
                item.delete()
        self.other.delete()
        self.assertEqual(list(Event.objects.values_list("actor", "actor_name")), [(None, "other")] * 2)

    def test_wrong_transitions_change_nothing(self):
        lead, case = self.lead(manager=self.manager), self.case(manager=self.manager)
        yesterday = timezone.now() - timedelta(days=1)
        for item, target, reported_at in (
            (lead, "triaged", None), (lead, "won", None), (case, "won", None),
            (case, "completed", None), (case, "triaged", yesterday), (case, "unknown", None),
        ):
            with self.subTest(item=item, target=target), self.assertRaises(ValidationError):
                self.move(item, self.manager, target, reported_at=reported_at)
        with self.assertRaises(ServiceCase.DoesNotExist):
            self.move(case, self.other, "triaged")
        with self.assertRaises(ValidationError):
            self.move(self.case(), self.manager, "triaged")
        for item in (lead, case):
            item.refresh_from_db()
            self.assertEqual((item.status, item.events.count()), ("new", 0))

    def test_event_belongs_to_exactly_one_request(self):
        now = timezone.now()
        for owners in ({}, {"sales_lead": self.lead(), "service_case": self.case()}):
            with self.assertRaises(IntegrityError), transaction.atomic():
                Event.objects.create(title="Тест", reported_at=now, **owners)

    def test_data_constraints(self):
        category = Category.objects.create(slug="pumps", name_ru="Насосы", name_kk="Сорғылар")
        Product.objects.create(slug="p-1", name_ru="Насос", name_kk="Сорғы", category=category, sku="P-1")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Product.objects.create(slug="p-2", name_ru="Насос", name_kk="Сорғы", category=category, sku="P-1")
        with self.assertRaises(ProtectedError):
            category.delete()
        case, technician = self.case(), Technician.objects.create(name="Тестовый мастер")
        visit = {"service_case": case, "technician": technician, "starts_at": timezone.now(), "duration": 60}
        first = Visit.objects.create(**visit)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Visit.objects.create(**visit)
        first.status = Visit.Status.RESCHEDULED
        first.save()
        Visit.objects.create(**visit)
        self.assertEqual(case.visits.count(), 2)
