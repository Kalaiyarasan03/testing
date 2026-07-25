from decimal import Decimal
from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import CateringEnquiryForm, CheckoutForm, NewsletterForm, ReservationForm
from .models import Event, Location, MenuCategory, MenuItem, NewsletterSubscriber, Order, OrderItem, Reservation


def home(request):
    return render(request, "home.html", {
        "locations": Location.objects.filter(is_active=True),
        "featured_items": MenuItem.objects.filter(is_available=True, is_featured=True).select_related("category")[:6],
        "events": Event.objects.filter(is_published=True, event_date__gte=timezone.localdate()).select_related("location")[:3],
    })


def about(request):
    return render(request, "about.html")


def menu(request):
    items = MenuItem.objects.filter(is_available=True).select_related("category").prefetch_related("available_at")
    categories = MenuCategory.objects.all()
    locations = Location.objects.filter(is_active=True)
    category_slug = request.GET.get("category", "")
    location_slug = request.GET.get("location", "")
    query = request.GET.get("q", "").strip()

    if category_slug:
        items = items.filter(category__slug=category_slug)
    if location_slug:
        items = items.filter(available_at__slug=location_slug)
    if query:
        items = items.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(category__name__icontains=query))

    return render(request, "menu.html", {
        "items": items.distinct(),
        "categories": categories,
        "locations": locations,
        "selected_category": category_slug,
        "selected_location": location_slug,
        "query": query,
    })


def menu_api(request):
    items = MenuItem.objects.filter(is_available=True).select_related("category").prefetch_related("available_at")
    data = [{
        "id": item.id,
        "name": item.name,
        "category": item.category.name,
        "description": item.description,
        "price": str(item.price),
        "vegetarian": item.vegetarian,
        "spice_level": item.spice_level,
        "locations": [location.slug for location in item.available_at.all()],
    } for item in items]
    return JsonResponse({"count": len(data), "items": data})


def locations(request):
    return render(request, "locations.html", {"locations": Location.objects.filter(is_active=True)})


def location_detail(request, slug):
    location = get_object_or_404(Location, slug=slug, is_active=True)
    featured = location.menu_items.filter(is_available=True, is_featured=True).select_related("category")[:4]
    return render(request, "location_detail.html", {"location": location, "featured_items": featured})


def events(request):
    events_list = Event.objects.filter(is_published=True).select_related("location")
    return render(request, "events.html", {"events": events_list})


def event_detail(request, slug):
    event = get_object_or_404(Event, slug=slug, is_published=True)
    return render(request, "event_detail.html", {"event": event})


def catering(request):
    if request.method == "POST":
        form = CateringEnquiryForm(request.POST)
        if form.is_valid():
            enquiry = form.save()
            send_mail(
                subject=f"New catering enquiry · {enquiry.name}",
                message=f"Reference: {str(enquiry.reference)[:8].upper()}\nGuests: {enquiry.guests}\nService: {enquiry.get_service_type_display()}\nPhone: {enquiry.phone}\nMessage: {enquiry.message}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.RESTAURANT_EMAIL],
                fail_silently=True,
            )
            messages.success(request, f"Thank you. Your catering reference is {str(enquiry.reference)[:8].upper()}.")
            return redirect("catering")
    else:
        form = CateringEnquiryForm()
    return render(request, "catering.html", {"form": form})


def delivery(request):
    return render(request, "delivery.html", {
        "locations": Location.objects.filter(is_active=True),
        "delivery_fee": settings.STANDARD_DELIVERY_FEE,
        "free_delivery_minimum": settings.FREE_DELIVERY_MINIMUM,
    })


def reservations(request):
    initial = {}
    location_slug = request.GET.get("location")
    if location_slug:
        location = Location.objects.filter(slug=location_slug, is_active=True).first()
        if location:
            initial["location"] = location

    if request.method == "POST":
        form = ReservationForm(request.POST)
        if form.is_valid():
            reservation = form.save()
            send_mail(
                subject=f"New reservation request · {reservation.location.name}",
                message=(
                    f"Reference: {str(reservation.reference)[:8].upper()}\n"
                    f"Guest: {reservation.name}\nPhone: {reservation.phone}\n"
                    f"Date: {reservation.reservation_date}\nTime: {reservation.reservation_time}\n"
                    f"Party: {reservation.party_size}\nRequests: {reservation.special_requests}"
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.RESTAURANT_EMAIL],
                fail_silently=True,
            )
            return redirect("reservation_success", reference=reservation.reference)
    else:
        form = ReservationForm(initial=initial)
    return render(request, "reservations.html", {"form": form, "locations": Location.objects.filter(is_active=True)})


def reservation_success(request, reference):
    reservation = get_object_or_404(Reservation, reference=reference)
    return render(request, "reservation_success.html", {"reservation": reservation})


def _get_cart(request):
    return request.session.setdefault("cart", {})


def _cart_lines(request):
    cart = _get_cart(request)
    item_ids = [int(item_id) for item_id in cart.keys() if str(item_id).isdigit()]
    items = MenuItem.objects.filter(id__in=item_ids, is_available=True).select_related("category")
    lines = []
    subtotal = Decimal("0.00")
    for item in items:
        quantity = max(1, int(cart.get(str(item.id), 1)))
        line_total = item.price * quantity
        subtotal += line_total
        lines.append({"item": item, "quantity": quantity, "line_total": line_total})
    return lines, subtotal


@require_POST
def cart_add(request, item_id):
    item = get_object_or_404(MenuItem, id=item_id, is_available=True)
    cart = _get_cart(request)
    key = str(item.id)
    cart[key] = min(int(cart.get(key, 0)) + 1, 25)
    request.session.modified = True
    messages.success(request, f"{item.name} added to your basket.")
    return redirect(request.POST.get("next") or "menu")


def cart(request):
    lines, subtotal = _cart_lines(request)
    return render(request, "cart.html", {"lines": lines, "subtotal": subtotal})


@require_POST
def cart_update(request):
    cart_data = _get_cart(request)
    for key in list(cart_data.keys()):
        raw = request.POST.get(f"qty_{key}", "1")
        try:
            quantity = int(raw)
        except ValueError:
            quantity = 1
        if quantity <= 0:
            cart_data.pop(key, None)
        else:
            cart_data[key] = min(quantity, 25)
    request.session.modified = True
    messages.success(request, "Basket updated.")
    return redirect("cart")


@require_POST
def cart_remove(request, item_id):
    cart_data = _get_cart(request)
    cart_data.pop(str(item_id), None)
    request.session.modified = True
    return redirect("cart")


def checkout(request):
    lines, subtotal = _cart_lines(request)
    if not lines:
        messages.info(request, "Your basket is empty.")
        return redirect("menu")

    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            order_type = form.cleaned_data["order_type"]
            delivery_fee = Decimal("0.00")
            if order_type == "delivery" and subtotal < settings.FREE_DELIVERY_MINIMUM:
                delivery_fee = settings.STANDARD_DELIVERY_FEE
            with transaction.atomic():
                order = form.save(commit=False)
                order.subtotal = subtotal
                order.delivery_fee = delivery_fee
                order.total = subtotal + delivery_fee
                order.save()
                for line in lines:
                    OrderItem.objects.create(
                        order=order,
                        menu_item=line["item"],
                        name=line["item"].name,
                        quantity=line["quantity"],
                        unit_price=line["item"].price,
                        line_total=line["line_total"],
                    )
            request.session["cart"] = {}
            send_mail(
                subject=f"New online order · {str(order.reference)[:8].upper()}",
                message=f"Customer: {order.customer_name}\nPhone: {order.phone}\nTotal: ${order.total}\nType: {order.get_order_type_display()}",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[settings.RESTAURANT_EMAIL],
                fail_silently=True,
            )
            return redirect("order_success", reference=order.reference)
    else:
        form = CheckoutForm()

    return render(request, "checkout.html", {
        "form": form,
        "lines": lines,
        "subtotal": subtotal,
        "delivery_fee": settings.STANDARD_DELIVERY_FEE,
        "free_delivery_minimum": settings.FREE_DELIVERY_MINIMUM,
    })


def order_success(request, reference):
    order = get_object_or_404(Order.objects.prefetch_related("items"), reference=reference)
    return render(request, "order_success.html", {"order": order})


@require_POST
def newsletter_signup(request):
    form = NewsletterForm(request.POST)
    if form.is_valid():
        email = form.cleaned_data["email"].lower()
        subscriber, created = NewsletterSubscriber.objects.get_or_create(email=email)
        if not subscriber.is_active:
            subscriber.is_active = True
            subscriber.save(update_fields=["is_active"])
        messages.success(request, "You are on the Anjana Kitchen update list.")
    else:
        messages.error(request, "Please enter a valid email address.")
    return redirect(request.POST.get("next") or reverse("home"))


def custom_404(request, exception):
    return render(request, "404.html", status=404)


def custom_500(request):
    return render(request, "500.html", status=500)
