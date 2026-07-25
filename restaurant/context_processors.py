from django.db.utils import OperationalError, ProgrammingError
from .forms import NewsletterForm
from .models import Location


def site_context(request):
    try:
        locations = Location.objects.filter(is_active=True)
    except (OperationalError, ProgrammingError):
        locations = []
    cart = request.session.get("cart", {}) if hasattr(request, "session") else {}
    return {
        "nav_locations": locations,
        "cart_count": sum(int(value) for value in cart.values()),
        "newsletter_form": NewsletterForm(),
    }
