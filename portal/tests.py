from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from . import workflow
from .models import Case, Category, Event, Product, Technician, Visit

User = get_user_model()


class DataAndRolesTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        group = Group.objects.create(name="Managers")
        cls.manager = User.objects.create_user("manager")
        cls.other = User.objects.create_user("other")
        group.user_set.add(cls.manager, cls.other)
        cls.admin = User.objects.create_superuser("admin")
        cls.visitor = User.objects.create_user("visitor")

    def make_case(self, **fields):
        data = {"kind": "repair", "customer": "Тестовый клиент", "phone": "+7 700 000 00 00", "language": "ru"}
        return Case.objects.create(**data | fields)

    def move(self, case, user, target, note="", reported_at=None):
        workflow.transition(case.pk, user, {"target": target, "note": note, "reported_at": reported_at})
        case.refresh_from_db()

    def test_anonymous_and_ordinary_users_cannot_open_crm(self):
        case = self.make_case()
        for url in ("/crm/", reverse("case_detail", args=[case.pk])):
            self.assertRedirects(self.client.get(url), f"/crm/login/?next={url}")
        self.assertEqual(self.client.get("/crm/settings/").status_code, 302)
        self.client.force_login(self.visitor)
        for url in ("/crm/", reverse("case_detail", args=[case.pk])):
            self.assertEqual(self.client.get(url).status_code, 403)

    def test_manager_sees_own_and_free_cases_admin_sees_all(self):
        own = self.make_case(manager=self.manager)
        free = self.make_case()
        foreign = self.make_case(manager=self.other)
        self.client.force_login(self.manager)
        page = self.client.get("/crm/")
        self.assertContains(page, own.number)
        self.assertContains(page, free.number)
        self.assertNotContains(page, foreign.number)
        self.assertEqual(self.client.get(reverse("case_detail", args=[foreign.pk])).status_code, 404)
        self.assertEqual(self.client.get("/crm/settings/").status_code, 302)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get("/crm/"), foreign.number)
        self.assertEqual(self.client.get("/crm/settings/").status_code, 200)

    def test_status_changes_keep_full_history(self):
        case = self.make_case(kind="sales", manager=self.manager)
        workflow.event(case, None, "Заявка получена")
        self.move(case, self.manager, "contacted", "Позвонили")
        self.move(case, self.manager, "quoted")
        self.move(case, self.manager, "won", "Оплачено")
        self.assertEqual(case.status, "won")
        self.assertEqual(list(case.events.values_list("title", "actor_name")), [
            ("Заявка получена", ""), ("Новая → Связались", "manager"),
            ("Связались → Предложение отправлено", "manager"),
            ("Предложение отправлено → Продажа завершена", "manager"),
        ])
        self.client.force_login(self.manager)
        self.assertContains(self.client.get(reverse("case_detail", args=[case.pk])), "Новая → Связались")

    def test_history_cannot_be_lost_with_case_or_user(self):
        case = self.make_case(kind="sales", manager=self.other)
        self.move(case, self.other, "contacted")
        with self.assertRaises(ProtectedError):
            case.delete()
        self.other.delete()
        saved = Event.objects.get(case=case)
        self.assertIsNone(saved.actor)
        self.assertEqual(saved.actor_name, "other")

    def test_wrong_transitions_change_nothing(self):
        case = self.make_case(manager=self.manager)
        for user, target, reported_at in (
            (self.manager, "won", None), (self.manager, "completed", None),
            (self.manager, "triaged", timezone.now() - timedelta(days=1)),
        ):
            with self.assertRaises(ValidationError):
                self.move(case, user, target, reported_at=reported_at)
        with self.assertRaises(Case.DoesNotExist):
            self.move(case, self.other, "triaged")
        case.refresh_from_db()
        self.assertEqual((case.status, case.events.count()), ("new", 0))

    def test_data_constraints(self):
        category = Category.objects.create(slug="pumps", name_ru="Насосы", name_kk="Сорғылар")
        Product.objects.create(slug="p-1", name_ru="Насос", name_kk="Сорғы", category=category, sku="P-1")
        with self.assertRaises(IntegrityError), transaction.atomic():
            Product.objects.create(slug="p-2", name_ru="Насос", name_kk="Сорғы", category=category, sku="P-1")
        with self.assertRaises(ProtectedError):
            category.delete()
        case, technician = self.make_case(), Technician.objects.create(name="Тестовый мастер")
        visit = {"case": case, "technician": technician, "starts_at": timezone.now(), "duration": 60}
        first = Visit.objects.create(**visit)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Visit.objects.create(**visit)
        first.status = Visit.Status.RESCHEDULED
        first.save()
        Visit.objects.create(**visit)
        self.assertEqual(case.visits.count(), 2)
