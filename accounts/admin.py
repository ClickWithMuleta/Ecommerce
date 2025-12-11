from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import Profile

class ProfileInline(admin.StackedInline):
    model = Profile
    can_delete = False
    verbose_name_plural = 'Profile'
    fk_name = 'user'

class UserAdmin(BaseUserAdmin):
    inlines = (ProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_active', 'date_joined', 'get_email_verified')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined', 'profile__email_verified')
    search_fields = ('username', 'first_name', 'last_name', 'email')
    ordering = ('-date_joined',)
    
    def get_email_verified(self, obj):
        try:
            return obj.profile.email_verified
        except Profile.DoesNotExist:
            return False
    get_email_verified.boolean = True
    get_email_verified.short_description = 'Email Verified'

    def get_queryset(self, request):
        return super().get_queryset(request).select_related('profile')

class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone_number', 'sex', 'country', 'email_verified', 'birthdate')
    list_filter = ('sex', 'country', 'email_verified', 'birthdate')
    search_fields = ('user__username', 'user__email', 'phone_number', 'country', 'region')
    ordering = ('-user__date_joined',)
    raw_id_fields = ('user',)

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
admin.site.register(Profile, ProfileAdmin)
