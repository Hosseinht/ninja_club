from django.contrib import admin
from django.db.models import Prefetch
from django.utils.html import format_html

from .models import Club, ClubCategory, ClubCategoryRelation


@admin.register(ClubCategory)
class ClubCategoryAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    list_per_page = 50


class ClubCategoryRelationInline(admin.TabularInline):
    model = ClubCategoryRelation
    autocomplete_fields = ("category",)
    extra = 1
    verbose_name = "Category Association"
    verbose_name_plural = "Category Associations"
    max_num = 5

    def get_queryset(self, request):
        return super().get_queryset(request).select_related("category", "club")


@admin.register(Club)
class ClubAdmin(admin.ModelAdmin):
    """
    Admin interface for Club model.
    """

    list_per_page = 50
    inlines = [ClubCategoryRelationInline]

    list_display = (
        "name",
        "owner",
        "number_of_members",
        "meeting_day",
        "meeting_time",
        "created_at",
        "updated_at",
    )
    list_filter = ("meeting_day", "number_of_members")
    search_fields = ("name", "owner__email")
    autocomplete_fields = ("owner",)
    readonly_fields = ("created_at", "updated_at", "logo_preview")

    fieldsets = (
        (None, {"fields": ("name", "owner", "phone_number", "short_description", "description")}),
        ("Meeting Info", {"fields": ("meeting_day", "meeting_time", "address")}),
        ("Media", {"fields": ("logo", "logo_preview")}),
        (
            "Social Links",
            {
                "fields": (
                    "website_link",
                    "facebook_link",
                    "youtube_link",
                    "x_link",
                    "instagram_link",
                    "other_link",
                )  #
            },
        ),
        ("Statistics", {"fields": ("number_of_members",)}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        qs = qs.select_related("owner").prefetch_related(
            Prefetch(
                "clubcategoryrelation_set",
                queryset=ClubCategoryRelation.objects.select_related("category"),
            )
        )
        return qs

    def logo_preview(self, obj):
        """Display a thumbnail of the club's logo."""
        if obj.logo:
            return format_html('<img src="{}" width="150" height="auto" />', obj.logo.url)
        return "No Logo"

    logo_preview.short_description = "Logo Preview"
