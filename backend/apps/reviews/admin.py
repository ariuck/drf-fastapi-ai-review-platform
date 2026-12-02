from django.contrib import admin

from .models import Review, ReviewAI, ReviewImage


class ReviewImageInline(admin.TabularInline):
    model = ReviewImage
    extra = 0


class ReviewAIInline(admin.StackedInline):
    model = ReviewAI
    extra = 0


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("id", "product", "user", "rating", "is_public", "created_at")
    list_filter = ("rating", "is_public")
    search_fields = ("content", "product__name", "user__username")
    inlines = [ReviewImageInline, ReviewAIInline]
