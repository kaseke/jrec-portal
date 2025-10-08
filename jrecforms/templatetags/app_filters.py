from django import template

register = template.Library()

@register.filter
def count_status(queryset, status):
    """
    Returns the count of objects in a queryset with a given status.
    Usage: {{ applications|count_status:"Pending" }}
    """
    return queryset.filter(appstatus=status).count()
