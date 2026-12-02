from django.contrib import admin

from .models import ReviewBookmark, ReviewComment, ReviewLike, ReviewReport


@admin.register(ReviewLike, ReviewBookmark)
class ReactionAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "review", "created_at")


@admin.register(ReviewComment)
class ReviewCommentAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "review", "content", "created_at")
    search_fields = ("content",)


@admin.register(ReviewReport)
class ReviewReportAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "review", "reason", "created_at")
