import re
import uuid
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.utils import timezone

from portal.models import SalesLead, ServiceCase

from .forms import CUSTOMER_TYPES, SERVICE_TYPES, normalize_phone

# Все данные вымышленные.
CONTACTS = {
    "customer_type": "individual",
    "name": "Тест Тестов",
    "phone": "8 (701) 000-00-01",
    "city": "Алматы",
    "consent": "on",
}
SALE = {**CONTACTS, "items_text": "Насос циркуляционный – 2 шт."}
REPAIR = {
    **CONTACTS,
    "service_type": "boiler_repair",
    "address": "ул. Примерная, 1",
    "equipment_model": "Demo 100",
    "description": "Котёл не запускается",
}
SALE_URL = "/ru/request-quote/"
REPAIR_URL = "/ru/service-request/"


class PublicFormTests(TestCase):
    def send(self, url, data, key=None, **changes):
        data = {**data, "form_key": key or uuid.uuid4(), **changes}
        return self.client.post(url, {k: v for k, v in data.items() if v is not None})

    def assert_rejected(self, url, data, field, **changes):
        response = self.send(url, data, **changes)
        self.assertEqual(response.status_code, 200)
        self.assertIn(field, response.context["form"].errors)
        self.assertFalse(SalesLead.objects.exists() or ServiceCase.objects.exists())
        return response

    def test_valid_sale_is_saved_and_confirmed(self):
        response = self.client.post(
            SALE_URL, {**SALE, "form_key": uuid.uuid4()}, follow=True
        )
        lead = SalesLead.objects.get()
        self.assertContains(response, lead.number)
        self.assertNotContains(response, lead.name)
        self.assertNotContains(response, lead.phone)
        self.assertEqual(lead.phone, "+77010000001")
        self.assertEqual(lead.language, "ru")
        self.assertIsNotNone(lead.consented_at)

    def test_valid_repair_is_saved_in_kazakh(self):
        response = self.client.post(
            "/kk/service-request/", {**REPAIR, "form_key": uuid.uuid4()}, follow=True
        )
        self.assertContains(response, "Өтінім қабылданды")
        self.assertEqual(ServiceCase.objects.get().language, "kk")

    def test_missing_required_fields_are_rejected(self):
        common = ["name", "phone", "city", "consent"]
        cases = [
            (SALE_URL, SALE, [*common, "items_text"]),
            (
                REPAIR_URL,
                REPAIR,
                [*common, "service_type", "address", "description", "equipment_model"],
            ),
        ]
        for url, data, fields in cases:
            for field in fields:
                with self.subTest(url=url, field=field):
                    self.assert_rejected(url, data, field, **{field: None})

    def test_invalid_values_are_rejected(self):
        yesterday = timezone.localdate() - timedelta(days=1)
        for field, value in [
            ("phone", "12345"),
            ("phone", "позвоните мне"),
            ("email", "не-почта"),
            ("preferred_date", yesterday.isoformat()),
            ("service_type", "unknown"),
            ("name", "   "),
            ("description", "я" * 5001),
        ]:
            with self.subTest(field=field, value=value):
                self.assert_rejected(REPAIR_URL, REPAIR, field, **{field: value})

    def test_rejected_form_keeps_input_and_shows_kazakh_error(self):
        response = self.assert_rejected("/kk/request-quote/", SALE, "phone", phone="1")
        self.assertContains(response, SALE["items_text"])
        self.assertContains(response, "Нөмірді толық көрсетіңіз")
        self.assertContains(response, 'aria-describedby="id_phone_error"')

    def test_errors_follow_page_order(self):
        response = self.send(REPAIR_URL, {})
        page = response.content.decode()
        links = re.findall(r'<li><a [^>]*href="#([^"]+)"', page)
        positions = [page.index(f'id="{field}"') for field in links]
        self.assertEqual(len(links), 9)
        self.assertEqual(positions, sorted(positions))

    def test_long_phone_format_is_accepted(self):
        self.send(SALE_URL, SALE, phone="8 (701) 000 - 00 - 01  ")
        self.assertEqual(SalesLead.objects.get().phone, "+77010000001")

    def test_unknown_model_can_be_marked(self):
        self.send(REPAIR_URL, REPAIR, equipment_model=None, unknown_model="on")
        self.assertEqual(ServiceCase.objects.get().equipment_model, "")

    def test_repeated_submission_does_not_create_duplicate(self):
        for url, data, model in [
            (SALE_URL, SALE, SalesLead),
            (REPAIR_URL, REPAIR, ServiceCase),
        ]:
            with self.subTest(url=url):
                key = uuid.uuid4()
                first = self.send(url, data, key)
                second = self.send(url, data, key)
                self.assertEqual(first.url, second.url)
                self.assertEqual(model.objects.count(), 1)

    def test_corrected_or_separate_request_is_not_lost(self):
        key = uuid.uuid4()
        self.send(SALE_URL, SALE, key)
        self.send(SALE_URL, SALE, key, items_text="Другой товар")
        self.send(SALE_URL, SALE)
        self.assertEqual(SalesLead.objects.count(), 3)

    def test_form_key_from_page_is_kept_after_error(self):
        page = self.client.get(SALE_URL).content.decode()
        key = re.search(r'name="form_key" value="([^"]+)"', page)[1]
        response = self.send(SALE_URL, SALE, key, phone="1")
        self.assertContains(response, key)

    def test_broken_form_key_does_not_lose_request(self):
        self.send(SALE_URL, SALE, "broken")
        self.assertEqual(SalesLead.objects.count(), 1)

    def test_bot_trap_blocks_request(self):
        self.assert_rejected(SALE_URL, SALE, "__all__", website="spam")

    def test_unknown_confirmation_is_404(self):
        response = self.client.get(f"{SALE_URL}done/{uuid.uuid4()}/")
        self.assertEqual(response.status_code, 404)

    def test_kazakh_pages_have_no_russian_leftovers(self):
        for page in ["", "request-quote/", "service-request/"]:
            with self.subTest(page=page):
                html = self.client.get(f"/kk/{page}").content.decode()
                for word in ["Заявк", "Город", "обязательн", "Выберите", "согласен"]:
                    self.assertNotIn(word, html)


class CrmTests(TestCase):
    """Заявка с сайта попадает в CRM из ALAU-9."""

    def setUp(self):
        self.client.post(SALE_URL, SALE)
        self.client.post(REPAIR_URL, REPAIR)
        self.items = [SalesLead.objects.get(), ServiceCase.objects.get()]

    def test_manager_sees_new_requests(self):
        manager = get_user_model().objects.create_user("manager")
        manager.groups.add(Group.objects.create(name="Managers"))
        self.client.force_login(manager)
        for item in self.items:
            self.assertEqual((item.status, item.manager), ("new", None))
            self.assertContains(self.client.get("/crm/"), item.number)
            page = self.client.get(item.get_absolute_url())
            self.assertContains(page, item.name)
            self.assertContains(page, "Заявка получена")

    def test_history_starts_once(self):
        key = uuid.uuid4()
        for _ in range(2):
            self.client.post(SALE_URL, {**SALE, "form_key": key})
        lead = SalesLead.objects.first()
        self.assertEqual(SalesLead.objects.count(), 2)
        self.assertEqual(lead.events.count(), 1)

    def test_translated_choices_match_models(self):
        self.assertEqual(SERVICE_TYPES, ServiceCase.ServiceType.choices)
        self.assertEqual(CUSTOMER_TYPES, SalesLead.CustomerType.choices)


class PhoneTests(TestCase):
    def test_normalize_phone(self):
        for raw, expected in [
            ("+7 701 000 00 01", "+77010000001"),
            ("87010000001", "+77010000001"),
            ("7010000001", "+77010000001"),
            ("+998 90 000 00 01", "+998900000001"),
            ("+7 701", None),
            ("8701000000a", None),
            ("", None),
        ]:
            with self.subTest(raw=raw):
                self.assertEqual(normalize_phone(raw), expected)
