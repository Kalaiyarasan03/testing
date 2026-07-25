from datetime import date, time, timedelta
from django.test import TestCase
from django.urls import reverse
from .models import Location, MenuCategory, MenuItem


class PublicPagesTests(TestCase):
    def setUp(self):
        self.location = Location.objects.create(
            name="Jurong East", slug="jurong-east", address_line_1="2 Venture Drive",
            postal_code="608526", phone="6253 1959", opening_hours="Daily", description="Test",
        )
        category = MenuCategory.objects.create(name="Briyani", slug="briyani")
        item = MenuItem.objects.create(category=category, name="Veg Briyani", slug="veg-briyani", price="9.60", vegetarian=True)
        item.available_at.add(self.location)

    def test_home_page(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)

    def test_menu_page(self):
        response = self.client.get(reverse("menu"))
        self.assertContains(response, "Veg Briyani")

    def test_reservation_submission(self):
        response = self.client.post(reverse("reservations"), {
            "location": self.location.id,
            "name": "Test Guest",
            "email": "guest@example.com",
            "phone": "90000000",
            "reservation_date": date.today() + timedelta(days=2),
            "reservation_time": time(19, 0),
            "party_size": 4,
            "occasion": "family",
            "special_requests": "",
        })
        self.assertEqual(response.status_code, 302)
