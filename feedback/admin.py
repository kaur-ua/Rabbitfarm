from django.contrib import admin
from .models import (
    Review,
    Idea,
    ProblemReport,
    ExperienceCategory,
    ExperiencePost,
    Comment,
    Vote,
    ProblemReply,
    ModerationLog,
    FeedbackRestriction,
)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("author", "rating", "moderation_status", "created_at")
    list_filter = ("rating", "moderation_status", "created_at")
    search_fields = ("author__username", "text")
    readonly_fields = ("created_at",)


@admin.register(Idea)
class IdeaAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "status", "moderation_status", "created_at")
    list_filter = ("status", "moderation_status", "created_at")
    search_fields = ("title", "description", "author__username")
    readonly_fields = ("created_at", "updated_at")

@admin.register(ProblemReport)
class ProblemReportAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "category",
        "status",
        "is_read",
        "created_at",
    )
    list_filter = ("status", "category", "is_read", "created_at")
    search_fields = ("title", "description", "author__username")
    readonly_fields = ("created_at", "updated_at")

    def change_view(self, request, object_id, form_url="", extra_context=None):
        if request.method == "GET":
            ProblemReport.objects.filter(
                pk=object_id,
                is_read=False,
            ).update(is_read=True)

        return super().change_view(
            request, object_id, form_url, extra_context
        )


@admin.register(ExperienceCategory)
class ExperienceCategoryAdmin(admin.ModelAdmin):
    list_display = ("name_uk", "name_en", "slug", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("name_uk", "name_en", "slug")
    readonly_fields = ("created_at",)
    prepopulated_fields = {"slug": ("name_en",)}

@admin.register(ExperiencePost)
class ExperiencePostAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "author",
        "category",
        "post_type",
        "moderation_status",
        "created_at",
    )
    list_filter = ("category", "post_type", "moderation_status", "created_at")
    search_fields = (
        "title",
        "text",
        "author__username",
        "category__name_uk",
        "category__name_en",
    )
    readonly_fields = ("created_at", "updated_at")

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ("author", "idea", "experience_post", "moderation_status", "created_at")
    list_filter = ("moderation_status", "created_at")
    search_fields = ("text", "author__username")
    readonly_fields = ("created_at",)


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ("user", "idea", "created_at")
    search_fields = ("user__username", "idea__title")
    readonly_fields = ("created_at",)


@admin.register(ProblemReply)
class ProblemReplyAdmin(admin.ModelAdmin):
    list_display = ("report", "author", "created_at")
    search_fields = ("report__title", "author__username", "text")
    readonly_fields = ("created_at",)


@admin.register(ModerationLog)
class ModerationLogAdmin(admin.ModelAdmin):
    list_display = ("content_type", "object_id", "action", "actor", "created_at")
    list_filter = ("content_type", "action", "created_at")
    search_fields = ("reason", "actor__username")
    readonly_fields = tuple(field.name for field in ModerationLog._meta.fields)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_view_permission(self, request, obj=None):
        return super().has_view_permission(request, obj)

@admin.register(FeedbackRestriction)
class FeedbackRestrictionAdmin(admin.ModelAdmin):
    list_display = (
        "user",
        "scope",
        "starts_at",
        "expires_at",
        "revoked_at",
    )
    list_filter = ("scope", "starts_at", "expires_at", "revoked_at")
    search_fields = ("user__username", "reason")
    readonly_fields = ("created_at",)
