from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html

from apps.users.models import Otp, User


# Register your models here.
class UserAdmin(BaseUserAdmin):
    list_display = (
        "email",
        "is_active",
        "is_verified",
        "is_staff",
        "is_superuser",
        "date_joined",
    )
    list_filter = (
        "is_active",
        "is_verified",
        "is_staff",
        "is_superuser",
        "date_joined",
    )
    search_fields = ("email",)
    ordering = ("-date_joined",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_verified",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important Dates", {"fields": ("last_login", "date_joined")}),
    )

    readonly_fields = ("last_login", "date_joined")

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "is_active",
                    "is_verified",
                    "is_staff",
                    "is_superuser",
                ),
            },
        ),
    )


@admin.register(Otp)
class OTPAdmin(admin.ModelAdmin):
    """
    Admin interface options for the OTP model.
    """

    list_display = (
        "user_email",  # Using a custom method to display user's email
        "otp_code",
        "created_at",
        "expires_at",
        "is_otp_valid",  # Using the model's method, displayed nicely
        "time_remaining_display",  # Custom method for better display
    )
    list_filter = (
        "created_at",
        "expires_at",
        ("user", admin.RelatedOnlyFieldListFilter),  # Efficient filter for ForeignKey
    )
    search_fields = (
        "user__email",  # Assuming your User model has an 'email' field
        "otp_code",
    )
    readonly_fields = (
        "otp_code",  # Usually generated, so read-only after creation
        "created_at",
        "expires_at_display",  # Displaying expires_at, perhaps making the actual field non-editable
        "is_otp_valid_display",  # Displaying validity status
        "time_remaining_display",
    )
    list_per_page = 25  # Number of items per page in the admin list view

    fieldsets = (
        (None, {"fields": ("user", "otp_code")}),
        (
            "Timestamps and Validity",
            {"fields": ("created_at", "expires_at_display", "is_otp_valid_display", "time_remaining_display")},
        ),
    )

    def get_queryset(self, request):
        # Optimize queryset by prefetching related user data
        return super().get_queryset(request).select_related("user")

    def user_email(self, obj):
        # Custom method to display user's email if available
        if obj.user:
            return obj.user.email if hasattr(obj.user, "email") else str(obj.user)
        return "-"

    user_email.short_description = "User Email"  # Column header
    user_email.admin_order_field = "user__email"  # Allow sorting by user's email

    def is_otp_valid(self, obj):
        # Custom method to display the validity of the OTP with a boolean icon
        valid = obj.is_valid()
        icon = "✅" if valid else "❌"
        return format_html("<span>{} {}</span>", icon, "Valid" if valid else "Expired")

    is_otp_valid.short_description = "Status"  # Column header
    is_otp_valid.admin_order_field = "expires_at"  # Sort based on expiry

    def is_otp_valid_display(self, obj):
        # For readonly_fields, to show in detail view
        return self.is_otp_valid(obj)

    is_otp_valid_display.short_description = "Current Status"

    def expires_at_display(self, obj):
        # To show in readonly_fields, perhaps formatted
        if obj.expires_at:
            return obj.expires_at.strftime("%Y-%m-%d %H:%M:%S %Z")
        return "-"

    expires_at_display.short_description = "Expires At"

    def time_remaining_display(self, obj):
        """
        Displays the time remaining for the OTP's validity in a human-readable format.
        """
        if obj.is_valid():
            time_left = obj.time_remaining  # Assuming your model has this property
            if time_left:
                total_seconds = int(time_left.total_seconds())
                minutes, seconds = divmod(total_seconds, 60)
                if minutes > 0:
                    return f"{minutes} min, {seconds} sec"
                return f"{seconds} sec"
        return "Expired"

    time_remaining_display.short_description = "Time Remaining"


admin.site.register(User, UserAdmin)
