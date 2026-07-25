from datetime import date, time, timedelta
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from restaurant.models import Event, Location, MenuCategory, MenuItem


class Command(BaseCommand):
    help = "Load editable Anjana Kitchen starter locations, menu items and events."

    def handle(self, *args, **options):
        jurong, _ = Location.objects.update_or_create(
            slug="jurong-east",
            defaults={
                "name": "Jurong East",
                "eyebrow": "Vision Exchange",
                "address_line_1": "2 Venture Drive",
                "address_line_2": "#01-43/44, Vision Exchange",
                "postal_code": "608526",
                "phone": "+65 6253 1959",
                "whatsapp": "+65 9385 5508",
                "email": "admin@anjanakitchen.com",
                "opening_hours": "Monday–Sunday\n6:00 AM–10:00 PM\nOpen daily",
                "description": "A lively all-day destination near Jurong East MRT for South Indian breakfasts, generous meal sets, biryani, curries and family dining.",
                "transport_note": "Approximately a 3-minute walk from Jurong East MRT.",
                "map_url": "https://www.google.com/maps/search/?api=1&query=2+Venture+Drive+Singapore+608526",
                "order_url": "https://anjanakitchen.sg/",
                "image_name": "location-jurong.svg",
                "is_active": True,
                "sort_order": 1,
            },
        )
        raffles, _ = Location.objects.update_or_create(
            slug="raffles-place",
            defaults={
                "name": "Raffles Place",
                "eyebrow": "Six Battery Road",
                "address_line_1": "6 Battery Road",
                "address_line_2": "#01-04",
                "postal_code": "049909",
                "phone": "+65 6592 4724",
                "whatsapp": "+65 9385 5508",
                "email": "admin@anjanakitchen.com",
                "opening_hours": "Monday–Sunday\n8:00 AM–10:00 PM\nOpen daily",
                "description": "Indian comfort food in the heart of the CBD, suited to quick lunches, team meals, after-work dinners and convenient pickup.",
                "transport_note": "A short walk from Raffles Place MRT.",
                "map_url": "https://www.google.com/maps/search/?api=1&query=6+Battery+Road+Singapore+049909",
                "order_url": "https://anjanakitchen.com/",
                "image_name": "location-raffles.svg",
                "is_active": True,
                "sort_order": 2,
            },
        )

        category_data = [
            ("Briyani", "Fragrant rice favourites and dum-style biryani.", 1),
            ("Set Lunch", "South Indian meals, thali and naan sets.", 2),
            ("Ala Carte Veg", "Paneer, dal and vegetable curries.", 3),
            ("House Favourites", "Popular tiffin, grills and curries.", 4),
            ("Sweets", "Traditional Indian sweets and warm desserts.", 5),
        ]
        categories = {}
        for name, description, order in category_data:
            category, _ = MenuCategory.objects.update_or_create(
                slug=slugify(name), defaults={"name": name, "description": description, "sort_order": order}
            )
            categories[name] = category

        menu_data = [
            ("Briyani", "Chicken Dum Briyani", 12.00, False, 2, True, "biryani.svg", "Slow-cooked chicken and aromatic basmati rice."),
            ("Briyani", "Mutton Dum Briyani", 13.80, False, 2, True, "biryani.svg", "Tender mutton layered with spiced basmati rice."),
            ("Briyani", "Fish Curry Briyani", 12.60, False, 2, False, "biryani.svg", "Briyani paired with homestyle fish curry."),
            ("Briyani", "Fish Fry Briyani", 15.00, False, 2, False, "biryani.svg", "Fragrant rice served with crisp spiced fish."),
            ("Briyani", "Vegetable Briyani", 9.60, True, 1, True, "biryani.svg", "Basmati rice cooked with vegetables and gentle spices."),
            ("Briyani", "Jeera Rice / Ghee Rice", 9.00, True, 0, False, "biryani.svg", "Choose cumin-scented rice or rich ghee rice."),
            ("Set Lunch", "South Indian Veg Meal", 10.20, True, 1, True, "thali.svg", "Rice, curries and classic accompaniments."),
            ("Set Lunch", "South Indian Chicken Meal", 12.00, False, 2, False, "thali.svg", "A complete meal with chicken curry and sides."),
            ("Set Lunch", "South Indian Mutton Meal", 12.60, False, 2, False, "thali.svg", "Mutton curry served as a hearty meal set."),
            ("Set Lunch", "South Indian Fish Curry Meal", 12.00, False, 2, False, "thali.svg", "Tangy fish curry with rice and accompaniments."),
            ("Set Lunch", "Anjana Special Veg Meal", 12.00, True, 1, True, "thali.svg", "An expanded vegetarian spread from the kitchen."),
            ("Set Lunch", "North Indian Thali Veg", 10.20, True, 1, False, "thali.svg", "North Indian curries, rice, bread and sides."),
            ("Set Lunch", "North Indian Thali Chicken", 12.00, False, 2, False, "thali.svg", "A balanced thali with chicken curry."),
            ("Set Lunch", "North Indian Thali Mutton", 12.60, False, 2, False, "thali.svg", "A rich mutton thali with classic sides."),
            ("Set Lunch", "Tandoori Chicken Naan Set", 13.20, False, 2, True, "tandoori.svg", "Tandoori chicken, naan and curry pairing."),
            ("Set Lunch", "Butter Chicken Naan Set", 13.20, False, 1, True, "curry.svg", "Creamy butter chicken served with naan."),
            ("Set Lunch", "Mutton Rogan Josh Naan Set", 14.40, False, 2, False, "curry.svg", "Mutton rogan josh with warm naan."),
            ("Set Lunch", "Vegetable Naan Set", 12.00, True, 1, False, "curry.svg", "Vegetable curry and freshly warmed naan."),
            ("Ala Carte Veg", "Aloo Gobi Masala", 9.00, True, 1, False, "curry.svg", "Potato and cauliflower in a spiced masala."),
            ("Ala Carte Veg", "Paneer Butter Masala", 10.20, True, 1, True, "curry.svg", "Paneer in a smooth tomato-butter gravy."),
            ("Ala Carte Veg", "Palak Paneer", 10.20, True, 1, False, "curry.svg", "Paneer cubes in a seasoned spinach gravy."),
            ("Ala Carte Veg", "Mutter Paneer Masala", 10.20, True, 1, False, "curry.svg", "Green peas and paneer in onion-tomato masala."),
            ("Ala Carte Veg", "Dal Fry", 6.60, True, 1, False, "curry.svg", "Comforting lentils tempered with spices."),
            ("Ala Carte Veg", "Dal Tadka", 6.60, True, 1, False, "curry.svg", "Yellow lentils finished with a fragrant tempering."),
            ("Ala Carte Veg", "Jaipuri Mix Vegetables", 10.20, True, 2, False, "curry.svg", "Mixed vegetables in a robust Rajasthani-style gravy."),
            ("Ala Carte Veg", "Mushroom Masala", 11.40, True, 2, False, "curry.svg", "Mushrooms folded through a savoury masala."),
            ("Ala Carte Veg", "Channa Masala", 9.00, True, 2, False, "curry.svg", "Chickpeas simmered with tomato and warming spices."),
            ("House Favourites", "Butter Chicken", 11.40, False, 1, True, "curry.svg", "Tandoori chicken in a silky tomato-butter sauce."),
            ("House Favourites", "Paneer Tikka", 10.20, True, 2, True, "tandoori.svg", "Marinated paneer grilled with peppers and onions."),
            ("House Favourites", "Plain Dosai", 3.00, True, 0, True, "dosa.svg", "Crisp fermented rice-lentil crepe with chutney."),
            ("Sweets", "Paruppu Poli", 2.40, True, 0, False, "sweets.svg", "Soft flatbread filled with sweet lentil and jaggery."),
            ("Sweets", "Adhirasam", 1.40, True, 0, False, "sweets.svg", "Traditional rice-flour and jaggery sweet."),
            ("Sweets", "Coconut Laddu", 1.40, True, 0, False, "sweets.svg", "Soft coconut sweet rolled by hand."),
            ("Sweets", "Bread Halwa", 2.20, True, 0, True, "sweets.svg", "Warm, rich bread pudding with Indian flavours."),
            ("Sweets", "Carrot Halwa", 2.20, True, 0, True, "sweets.svg", "Slow-cooked carrots, milk and aromatic spice."),
            ("Sweets", "Gulab Jamun", 1.40, True, 0, False, "sweets.svg", "Soft milk dumpling soaked in fragrant syrup."),
        ]

        for index, row in enumerate(menu_data, start=1):
            category_name, name, price, vegetarian, spice, featured, image, description = row
            item, _ = MenuItem.objects.update_or_create(
                slug=slugify(name),
                defaults={
                    "category": categories[category_name],
                    "name": name,
                    "description": description,
                    "price": price,
                    "vegetarian": vegetarian,
                    "spice_level": spice,
                    "is_featured": featured,
                    "is_available": True,
                    "image_name": image,
                    "sort_order": index,
                },
            )
            item.available_at.set([jurong, raffles])

        today = date.today()
        events = [
            ("Weekend Briyani Table", "weekend-briyani-table", "A relaxed Saturday spread built around our dum briyani favourites.", "Bring family and friends for sharing plates, fresh breads and sweets. Reserve ahead for larger groups.", today + timedelta(days=21), time(12, 0), time(21, 0), jurong),
            ("Corporate Lunch Tasting", "corporate-lunch-tasting", "Sample practical lunch combinations for office teams and recurring orders.", "Meet our catering team, taste selected meal formats and discuss delivery schedules for your workplace.", today + timedelta(days=50), time(11, 30), time(15, 0), raffles),
            ("Festival Family Feast", "festival-family-feast", "A celebratory menu of vegetarian and non-vegetarian favourites.", "A festive dining day with special sharing dishes, sweets and family-friendly seating at both outlets.", today + timedelta(days=90), time(11, 0), time(21, 30), jurong),
        ]
        for title, slug, summary, description, event_date, start, end, location in events:
            Event.objects.update_or_create(slug=slug, defaults={
                "title": title, "summary": summary, "description": description,
                "event_date": event_date, "start_time": start, "end_time": end,
                "location": location, "image_name": "events.svg", "is_published": True,
            })

        self.stdout.write(self.style.SUCCESS("Anjana Kitchen demo content is ready."))
