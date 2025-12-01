from django import template
from datetime import datetime

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Template filter to get dictionary item by key."""
    if dictionary is None:
        return None
    return dictionary.get(key)

@register.filter
def make_list(value):
    """Convert a string into a list of characters."""
    return list(value)

@register.simple_tag
def get_today_hours(shop):
    """Get today's operating hours for a shop."""
    if shop.is_24_7:
        return None

    now = datetime.now()
    weekday = now.weekday()  # 0=Monday, 6=Sunday

    day_fields = [
        ('monday', 0), ('tuesday', 1), ('wednesday', 2), ('thursday', 3),
        ('friday', 4), ('saturday', 5), ('sunday', 6)
    ]

    day_name, _ = day_fields[weekday]
    open_field = getattr(shop, f'{day_name}_open', None)
    close_field = getattr(shop, f'{day_name}_close', None)

    if open_field and close_field:
        return (open_field, close_field)
    return None












