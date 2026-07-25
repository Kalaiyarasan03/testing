from datetime import date, timedelta
from django import forms
from .models import CateringEnquiry, Location, NewsletterSubscriber, Order, Reservation


class StyledFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            css = "form-control"
            if isinstance(field.widget, forms.CheckboxInput):
                css = "form-check-input"
            field.widget.attrs["class"] = f"{field.widget.attrs.get('class', '')} {css}".strip()


class ReservationForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Reservation
        fields = [
            "location", "name", "email", "phone", "reservation_date",
            "reservation_time", "party_size", "occasion", "special_requests",
        ]
        widgets = {
            "reservation_date": forms.DateInput(attrs={"type": "date"}),
            "reservation_time": forms.TimeInput(attrs={"type": "time"}),
            "party_size": forms.NumberInput(attrs={"min": 1, "max": 30}),
            "special_requests": forms.Textarea(attrs={"rows": 4, "placeholder": "High chair, dietary notes, celebration details…"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["location"].queryset = Location.objects.filter(is_active=True)
        self.fields["name"].widget.attrs["placeholder"] = "Full name"
        self.fields["phone"].widget.attrs["placeholder"] = "+65 9XXX XXXX"

    def clean_reservation_date(self):
        selected = self.cleaned_data["reservation_date"]
        if selected < date.today():
            raise forms.ValidationError("Please choose today or a future date.")
        if selected > date.today() + timedelta(days=120):
            raise forms.ValidationError("Reservations can be requested up to 120 days ahead.")
        return selected


class CateringEnquiryForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = CateringEnquiry
        fields = ["name", "company", "email", "phone", "event_date", "guests", "service_type", "venue", "budget_range", "message"]
        widgets = {
            "event_date": forms.DateInput(attrs={"type": "date"}),
            "guests": forms.NumberInput(attrs={"min": 5}),
            "message": forms.Textarea(attrs={"rows": 5, "placeholder": "Tell us about menu preferences, dietary needs and service style."}),
        }

    def clean_event_date(self):
        selected = self.cleaned_data.get("event_date")
        if selected and selected < date.today():
            raise forms.ValidationError("Please choose a future event date.")
        return selected


class NewsletterForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = NewsletterSubscriber
        fields = ["email"]
        widgets = {"email": forms.EmailInput(attrs={"placeholder": "Email address", "aria-label": "Email address"})}


class CheckoutForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Order
        fields = [
            "location", "customer_name", "phone", "email", "order_type", "address",
            "postal_code", "requested_date", "requested_time", "payment_method", "notes",
        ]
        widgets = {
            "requested_date": forms.DateInput(attrs={"type": "date"}),
            "requested_time": forms.TimeInput(attrs={"type": "time"}),
            "notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Less spicy, no onion, delivery instructions…"}),
            "address": forms.TextInput(attrs={"placeholder": "Delivery address"}),
            "postal_code": forms.TextInput(attrs={"placeholder": "6-digit postal code", "maxlength": 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["location"].queryset = Location.objects.filter(is_active=True)

    def clean_requested_date(self):
        selected = self.cleaned_data["requested_date"]
        if selected < date.today():
            raise forms.ValidationError("Please choose today or a future date.")
        if selected > date.today() + timedelta(days=30):
            raise forms.ValidationError("Online orders can be scheduled up to 30 days ahead.")
        return selected

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("order_type") == "delivery":
            if not cleaned.get("address"):
                self.add_error("address", "Delivery address is required.")
            postal_code = (cleaned.get("postal_code") or "").strip()
            if not (postal_code.isdigit() and len(postal_code) == 6):
                self.add_error("postal_code", "Enter a valid 6-digit Singapore postal code.")
        return cleaned
