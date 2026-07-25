from django.contrib import admin
from .models import (
    CateringEnquiry, Event, Location, MenuCategory, MenuItem,
    NewsletterSubscriber, Order, OrderItem, Reservation,
)


@admin.register(Location)
class LocationAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "postal_code", "is_active", "sort_order")
    list_editable = ("is_active", "sort_order")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(MenuCategory)
class MenuCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "sort_order")
    list_editable = ("sort_order",)
    prepopulated_fields = {"slug": ("name",)}


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "price", "vegetarian", "is_featured", "is_available")
    list_filter = ("category", "vegetarian", "is_featured", "is_available", "available_at")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("available_at",)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ("title", "event_date", "start_time", "location", "is_published")
    list_filter = ("is_published", "location")
    prepopulated_fields = {"slug": ("title",)}


@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ("name", "location", "reservation_date", "reservation_time", "party_size", "status")
    list_filter = ("status", "location", "reservation_date")
    search_fields = ("name", "email", "phone", "reference")
    readonly_fields = ("reference", "created_at")


@admin.register(CateringEnquiry)
class CateringEnquiryAdmin(admin.ModelAdmin):
    list_display = ("name", "service_type", "guests", "event_date", "status", "created_at")
    list_filter = ("status", "service_type")
    search_fields = ("name", "company", "email", "phone", "reference")
    readonly_fields = ("reference", "created_at")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ("name", "quantity", "unit_price", "line_total")


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ("short_reference", "customer_name", "location", "order_type", "total", "status", "created_at")
    list_filter = ("status", "location", "order_type", "payment_method")
    search_fields = ("customer_name", "phone", "email", "reference")
    readonly_fields = ("reference", "subtotal", "delivery_fee", "total", "created_at")
    inlines = [OrderItemInline]

    @admin.display(description="Reference")
    def short_reference(self, obj):
        return str(obj.reference)[:8].upper()


admin.site.register(NewsletterSubscriber)
