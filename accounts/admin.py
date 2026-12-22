from django.contrib import admin, messages
from django.utils.html import format_html
from django.urls import reverse

from . import models
from bingo_app.utils import SiteLinkMixin


class TeamMembershipInline(admin.TabularInline):
    # Allows team membership to be editable on Team admin form
    model = models.TeamMembership
    extra = 0
    autocomplete_fields = ['account']
    fields = ['icon', 'account']
    readonly_fields = ['icon']

    @admin.display(description='Profile Picture')
    def icon(self, obj):
        return format_html(
            "<img src='{}' width='50' height='50' alt=''>",
            obj.account.get_profile_picture_url(),
        )

class AccountTeamMembershipInline(admin.TabularInline):
    # Allows team membership to be editable on Account admin form
    model = models.TeamMembership
    fk_name = 'account'
    max_num = 1
    extra = 0
    autocomplete_fields = ('team',)
    fields = ('colour', 'team')
    readonly_fields = ('colour',)

    @admin.display(description='Team colour')
    def colour(self, obj):
        return format_html(
            "<span style='display:inline-block; width:20px; height:20px; background:{}'></span>",
            obj.team.colour,
        )


@admin.register(models.Account)
class AccountAdmin(SiteLinkMixin, admin.ModelAdmin):
    list_display = ['icon', 'name', 'phone_number', 'team', 'is_active', 'date_activated','site_link']
    list_display_links = ['icon', 'name']
    list_filter = ['membership__team', 'is_active']
    list_select_related = ['membership__team']
    search_fields = ['name', 'phone_number']
    sortable_by = ['name', 'phone_number', 'is_active', 'date_activated']

    actions = ['create_invite_link_action']

    readonly_fields = ['username', 'team', 'is_active', 'date_activated']
    fields = ['profile_picture', 'name', 'username', 'phone_number', 'team', 'is_active', 'date_activated']
    inlines = [AccountTeamMembershipInline]

    @admin.display(description='Profile Picture')
    def icon(self, obj):
        return format_html(
            "<img src='{}' width='50' height='50' alt=''>",
            obj.get_profile_picture_url(),
        )

    @admin.display(description='Team')
    def team(self, obj):
        membership = getattr(obj, 'membership', None)
        if not membership:
            return None

        url = reverse('admin:accounts_team_change', args=[membership.team.pk])
        return format_html("<a href='{}'>{}</a>", url, membership.team.team_name)

    @admin.action(description='Generate invite link')
    def create_invite_link_action(self, request, queryset):
        # for now just enforcing one at a time. change this when decided what to do with these links
        if queryset.count() != 1:
            self.message_user(request, 'One at a time please', messages.ERROR)
            return

        account = queryset.get()
        if account.is_active:
            self.message_user(request, 'Account already active', messages.WARNING)
            return

        self.message_user(request, account.create_invite_link(), messages.SUCCESS)

    def get_queryset(self, request):
        qs = super(AccountAdmin, self).get_queryset(request)
        return qs.filter(is_superuser=False)

    def save_model(self, request, obj, form, change):
        if not change:
            models.Account.objects.format_user(obj, phone_number=obj.phone_number)
        super().save_model(request, obj, form, change)

@admin.register(models.Team)
class TeamAdmin(SiteLinkMixin, admin.ModelAdmin):
    list_display = ['colour_square', 'team_name', 'site_link']
    list_display_links = ['colour_square', 'team_name']
    search_fields = ['team_name']

    fields = ['colour', 'team_name']
    inlines = [TeamMembershipInline]

    @admin.display(description='Colour')
    def colour_square(self, obj):
        return format_html(
            "<span style='display:inline-block; width:20px; height:20px; background:{}'></span>",
            obj.colour,
        )