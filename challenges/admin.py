from django.contrib import admin
from django.utils.html import format_html

from . import models

@admin.register(models.Grid)
class GridAdmin(admin.ModelAdmin):
    list_display = ['colour_box', 'code', 'name']
    list_display_links = ['colour_box', 'code', 'name']

    @admin.display(description='Grid colour')
    def colour_box(self, obj):
        return format_html("<span style='display:inline-block; width:20px; height:20px; background:{}'></span>", obj.colour)

@admin.register(models.Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ['grid', 'code', 'name', 'authors_list']
    list_display_links = ['code', 'name']
    list_filter =  ['grid', 'authors']
    search_fields = ['code', 'name']
    sortable_by = ['grid', 'code', 'name', 'authors_list']

    readonly_fields = ['code']

    # currently when assigning a grid position, it uses a number dropdown for row and column.
    # can this be done with letter and number? or even selecting a position graphically?
    # probably not worth graphically, committee usually plans grids in other places

    @admin.display(description='Authors')
    def authors_list(self, obj):
        return ', '.join(str(author) for author in obj.authors.all())