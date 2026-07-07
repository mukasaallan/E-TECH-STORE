from decimal import Decimal, ROUND_HALF_UP
from django import template

register = template.Library()


@register.filter
def ugx(value):
    """Format a number as UGX currency with thousands separators.

    Examples:
        1234567.89 -> 'UGX 1,234,568'
        0 -> 'UGX 0'
    """
    try:
        if value is None:
            return 'UGX 0'
        # Convert to Decimal for consistent rounding
        val = Decimal(value)
        # Round to nearest integer (UGX usually has no decimals)
        val = val.quantize(Decimal('1'), rounding=ROUND_HALF_UP)
        return f"UGX {val:,.0f}"
    except Exception:
        return value
