from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, FarmerProfile
from django.core.mail import send_mail


@admin.action(description='Approve selected farmers')
def approve_farmers(modeladmin, request, queryset):
    for profile in queryset:
        profile.user.is_verified = True
        profile.user.save()
        try:
            send_mail(
                'Your farmer account has been approved!',
                f'Congratulations {profile.user.username}! Your farm "{profile.farm_name}" has been approved.',
                'noreply@farmermarketplace.com',
                [profile.user.email],
                fail_silently=True,
            )
        except Exception:
            pass


@admin.register(FarmerProfile)
class FarmerProfileAdmin(admin.ModelAdmin):
    list_display = ('farm_name', 'user', 'farm_location', 'get_is_verified', 'created_at')
    list_filter = ('user__is_verified',)
    actions = [approve_farmers]

    def get_is_verified(self, obj):
        return obj.user.is_verified
    get_is_verified.boolean = True
    get_is_verified.short_description = 'Verified'


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'user_type', 'is_verified', 'is_active', 'date_joined')
    list_filter = ('user_type', 'is_verified', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('user_type', 'phone', 'address', 'is_verified', 'profile_picture')}),
    )
