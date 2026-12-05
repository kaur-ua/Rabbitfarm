from django.contrib import admin
from .models import (
    Review,
    Idea,
    ProblemReport,
    ExperiencePost,
    Comment,
    Vote,
    ProblemReply,
    ModerationLog,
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
    list_display = ("title", "author", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("title", "description", "author__username")
    readonly_fields = ("created_at", "updated_at")


@admin.register(ExperiencePost)
class ExperiencePostAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "post_type", "moderation_status", "created_at")
    list_filter = ("post_type", "moderation_status", "created_at")
    search_fields = ("title", "text", "author__username")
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
    list_display = ("content_type", "object_id", "action", "moderator", "created_at")
    list_filter = ("content_type", "action", "created_at")
    search_fields = ("reason", "moderator__username")
    readonly_fields = ("created_at",)
