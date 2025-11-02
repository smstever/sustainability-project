from django.contrib import admin
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin


@admin.action(description="Suspend selected users (login allowed)")
def suspend_selected(modeladmin, request, queryset):
    suspended_group, _ = Group.objects.get_or_create(name="Suspended")

    for user in queryset:
        user.is_active = True
        user.groups.add(suspended_group)
        user.save()


@admin.action(description="Reinstate selected users")
def reinstate_selected(modeladmin, request, queryset):
    suspended_group, _ = Group.objects.get_or_create(name="Suspended")

    for user in queryset:
        user.groups.remove(suspended_group)
        user.is_active = True
        user.save()


class UserAdmin(BaseUserAdmin):
    actions = [suspend_selected, reinstate_selected]


admin.site.unregister(User)
admin.site.register(User, UserAdmin)
