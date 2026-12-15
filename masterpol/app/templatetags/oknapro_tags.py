from django import template
from django.db.models import Sum, F
from app.models import Partner, Order, Material

register = template.Library()

@register.simple_tag
def total_partners():
    return Partner.objects.count()

@register.simple_tag
def total_revenue():
    result = Order.objects.filter(status='fulfilled').aggregate(total=Sum('total_amount'))
    return result['total'] or 0

@register.simple_tag
def low_stock_count():
    return Material.objects.filter(stock_quantity__lt=F('min_quantity')).count()

@register.inclusion_tag('app/tags/recent_orders.html')
def show_recent_orders(count=5):
    orders = Order.objects.select_related('partner').order_by('-created_at')[:count]
    return {'orders': orders}

@register.filter
def currency(value):
    try:
        return f"{float(value):,.2f} ₽".replace(',', ' ')
    except (ValueError, TypeError):
        return value

@register.filter
def partner_type_badge(value):
    badges = {
        'dealer': 'bg-primary',
        'install_team': 'bg-success',
        'construction': 'bg-info',
        'retail': 'bg-warning text-dark',
    }
    return badges.get(value, 'bg-secondary')

@register.filter
def order_status_badge(value):
    badges = {
        'new': 'bg-secondary',
        'awaiting_payment': 'bg-warning text-dark',
        'in_production': 'bg-info',
        'ready': 'bg-primary',
        'fulfilled': 'bg-success',
        'cancelled': 'bg-danger',
    }
    return badges.get(value, 'bg-secondary')
