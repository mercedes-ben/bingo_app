from django.utils.html import format_html
from django.contrib.admin import display

class SiteLinkMixin:
    @display(description='View on site')
    def site_link(self, obj):
        url = getattr(obj, 'get_absolute_url', None)
        if url:
            return format_html('<a href={}>➤</a>', url())