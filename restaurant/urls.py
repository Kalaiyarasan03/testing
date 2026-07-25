from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("menu/", views.menu, name="menu"),
    path("api/menu/", views.menu_api, name="menu_api"),
    path("locations/", views.locations, name="locations"),
    path("locations/<slug:slug>/", views.location_detail, name="location_detail"),
    path("events/", views.events, name="events"),
    path("events/<slug:slug>/", views.event_detail, name="event_detail"),
    path("catering/", views.catering, name="catering"),
    path("delivery/", views.delivery, name="delivery"),
    path("reservations/", views.reservations, name="reservations"),
    path("reservations/success/<uuid:reference>/", views.reservation_success, name="reservation_success"),
    path("basket/", views.cart, name="cart"),
    path("basket/add/<int:item_id>/", views.cart_add, name="cart_add"),
    path("basket/update/", views.cart_update, name="cart_update"),
    path("basket/remove/<int:item_id>/", views.cart_remove, name="cart_remove"),
    path("checkout/", views.checkout, name="checkout"),
    path("orders/success/<uuid:reference>/", views.order_success, name="order_success"),
    path("newsletter/", views.newsletter_signup, name="newsletter_signup"),
]
