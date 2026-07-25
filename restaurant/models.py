import uuid
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse


class Location(models.Model):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    eyebrow = models.CharField(max_length=80, blank=True)
    address_line_1 = models.CharField(max_length=180)
    address_line_2 = models.CharField(max_length=180, blank=True)
    postal_code = models.CharField(max_length=10)
    phone = models.CharField(max_length=30)
    whatsapp = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    opening_hours = models.TextField(help_text="Use one line per opening-hours entry.")
    description = models.TextField()
    transport_note = models.CharField(max_length=220, blank=True)
    map_url = models.URLField(blank=True)
    order_url = models.URLField(blank=True)
    image_name = models.CharField(max_length=80, default="location-jurong.svg")
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        return reverse("location_detail", args=[self.slug])

    @property
    def full_address(self):
        parts = [self.address_line_1, self.address_line_2, f"Singapore {self.postal_code}"]
        return ", ".join(part for part in parts if part)


class MenuCategory(models.Model):
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.CharField(max_length=240, blank=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Menu categories"

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    SPICE_LEVELS = [(0, "Not spicy"), (1, "Mild"), (2, "Medium"), (3, "Hot")]

    category = models.ForeignKey(MenuCategory, on_delete=models.PROTECT, related_name="items")
    name = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    description = models.CharField(max_length=320, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    vegetarian = models.BooleanField(default=False)
    spice_level = models.PositiveSmallIntegerField(choices=SPICE_LEVELS, default=0)
    available_at = models.ManyToManyField(Location, related_name="menu_items", blank=True)
    is_featured = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)
    image_name = models.CharField(max_length=80, default="thali.svg")
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["category__sort_order", "sort_order", "name"]

    def __str__(self):
        return self.name


class Event(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(unique=True)
    summary = models.CharField(max_length=260)
    description = models.TextField()
    event_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField(null=True, blank=True)
    location = models.ForeignKey(Location, on_delete=models.SET_NULL, null=True, blank=True, related_name="events")
    booking_url = models.URLField(blank=True)
    image_name = models.CharField(max_length=80, default="events.svg")
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ["event_date", "start_time"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("event_detail", args=[self.slug])


class Reservation(models.Model):
    STATUS_CHOICES = [
        ("new", "New"),
        ("confirmed", "Confirmed"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]
    OCCASION_CHOICES = [
        ("", "No special occasion"),
        ("birthday", "Birthday"),
        ("anniversary", "Anniversary"),
        ("business", "Business meal"),
        ("family", "Family gathering"),
        ("other", "Other"),
    ]

    reference = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="reservations")
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    reservation_date = models.DateField()
    reservation_time = models.TimeField()
    party_size = models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(30)])
    occasion = models.CharField(max_length=20, choices=OCCASION_CHOICES, blank=True)
    special_requests = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.name} · {self.location} · {self.reservation_date}"


class CateringEnquiry(models.Model):
    SERVICE_CHOICES = [
        ("corporate", "Corporate meal"),
        ("buffet", "Buffet catering"),
        ("party", "Private party"),
        ("bulk", "Bulk food order"),
        ("custom", "Custom request"),
    ]
    STATUS_CHOICES = [("new", "New"), ("contacted", "Contacted"), ("won", "Confirmed"), ("closed", "Closed")]

    reference = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    name = models.CharField(max_length=120)
    company = models.CharField(max_length=140, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=30)
    event_date = models.DateField(null=True, blank=True)
    guests = models.PositiveIntegerField(validators=[MinValueValidator(5), MaxValueValidator(5000)])
    service_type = models.CharField(max_length=20, choices=SERVICE_CHOICES)
    venue = models.CharField(max_length=220)
    budget_range = models.CharField(max_length=100, blank=True)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Catering enquiries"

    def __str__(self):
        return f"{self.name} · {self.get_service_type_display()}"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class Order(models.Model):
    ORDER_TYPES = [("pickup", "Self pickup"), ("delivery", "Delivery")]
    PAYMENT_METHODS = [
        ("paynow", "PayNow after confirmation"),
        ("cash", "Cash on pickup/delivery"),
    ]
    STATUS_CHOICES = [
        ("new", "New"),
        ("confirmed", "Confirmed"),
        ("preparing", "Preparing"),
        ("ready", "Ready"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    reference = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    location = models.ForeignKey(Location, on_delete=models.PROTECT, related_name="orders")
    customer_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    order_type = models.CharField(max_length=20, choices=ORDER_TYPES)
    address = models.CharField(max_length=220, blank=True)
    postal_code = models.CharField(max_length=10, blank=True)
    requested_date = models.DateField()
    requested_time = models.TimeField()
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    notes = models.TextField(blank=True)
    subtotal = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    delivery_fee = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=9, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Order {str(self.reference)[:8].upper()} · {self.customer_name}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.SET_NULL, null=True, blank=True)
    name = models.CharField(max_length=140)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(max_digits=8, decimal_places=2)
    line_total = models.DecimalField(max_digits=9, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} × {self.name}"
