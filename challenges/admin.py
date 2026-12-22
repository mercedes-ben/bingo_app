from django.contrib import admin, messages
from django.utils.html import format_html

from bingo_app.utils import SiteLinkMixin

from . import models


class ScoringCriterionInline(admin.TabularInline):
    model = models.ScoringCriterion
    extra = 1
    fields = ['description', 'max_points', 'is_bonus']
    

@admin.register(models.Grid)
class GridAdmin(SiteLinkMixin, admin.ModelAdmin):
    list_display = ['colour_box', 'code', 'name', 'site_link']
    list_display_links = ['colour_box', 'code', 'name']

    @admin.display(description='Grid colour')
    def colour_box(self, obj):
        return format_html("<span style='display:inline-block; width:20px; height:20px; background:{}'></span>", obj.colour)

@admin.register(models.Challenge)
class ChallengeAdmin(SiteLinkMixin, admin.ModelAdmin):
    list_display = ['grid', 'code', 'name', 'points', 'bonus_points', 'total_points', 'authors_list', 'site_link']
    list_display_links = ['code', 'name']
    list_filter =  ['grid', 'authors']
    search_fields = ['code', 'name']
    readonly_fields = ['code']

    actions = ['recalculate_points']

    inlines = [ScoringCriterionInline]

    # currently when assigning a grid position, it uses a number dropdown for row and column.
    # can this be done with letter and number? or even selecting a position graphically?
    # probably not worth graphically, committee usually plans grids in other places

    @admin.display(description='Total points')
    def total_points(self, obj):
        return (obj.points or 0) + (obj.bonus_points or 0)

    @admin.display(description='Authors', ordering='name')
    def authors_list(self, obj):
        return ', '.join(str(author) for author in obj.authors.all())

    @admin.action(description='Recalculate points')
    def recalculate_points(self, request, queryset):
        for challenge in queryset.all():
            challenge.update_points()

        self.message_user(request, 'Recalculated points', messages.SUCCESS)