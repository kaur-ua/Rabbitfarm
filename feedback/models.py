from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _, get_language
from django.utils import timezone
from django.contrib.contenttypes.fields import GenericForeignKey
from django.contrib.contenttypes.models import ContentType


class ModerationStatus(models.TextChoices):
    PENDING = "pending", _("Pending")
    APPROVED = "approved", _("Approved")
    REJECTED = "rejected", _("Rejected")
    HIDDEN = "hidden", _("Hidden")


class Review(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feedback_reviews",
        verbose_name=_("Author"),
    )
    rating = models.PositiveSmallIntegerField(
        choices=[(i, str(i)) for i in range(1, 6)],
        verbose_name=_("Rating"),
    )
    text = models.TextField(verbose_name=_("Review"))
    moderation_status = models.CharField(
        max_length=20,
        choices=ModerationStatus.choices,
        default=ModerationStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author} — {self.rating}/5"


class Idea(models.Model):
    class Status(models.TextChoices):
        NEW = "new", _("New")
        UNDER_REVIEW = "under_review", _("Under review")
        PLANNED = "planned", _("Planned")
        IN_PROGRESS = "in_progress", _("In progress")
        COMPLETED = "completed", _("Completed")
        DECLINED = "declined", _("Declined")

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feedback_ideas",
    )
    title = models.CharField(max_length=200, verbose_name=_("Title"))
    description = models.TextField(verbose_name=_("Description"))
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )
    moderation_status = models.CharField(
        max_length=20,
        choices=ModerationStatus.choices,
        default=ModerationStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class ProblemReport(models.Model):
    class Category(models.TextChoices):
        USAGE = "usage", _("RabbitFarm usage question")
        ERROR = "error", _("Error or incorrect operation")
        OTHER = "other", _("Other question")
    class Status(models.TextChoices):
        NEW = "new", _("New")
        UNDER_REVIEW = "under_review", _("Under review")
        IN_PROGRESS = "in_progress", _("In progress")
        NEED_INFO = "need_info", _("Information required")
        RESOLVED = "resolved", _("Resolved")
        CLOSED = "closed", _("Closed")

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="problem_reports",
    )
    title = models.CharField(max_length=200, verbose_name=_("Title"))
    description = models.TextField(verbose_name=_("Description"))
    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.OTHER,
        verbose_name=_("Category"),
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.NEW,
    )

    is_read = models.BooleanField(
        default=False,
        verbose_name=_("Read by administrator"),
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class ExperienceCategory(models.Model):
    name_uk = models.CharField(max_length=100, verbose_name=_("Name (Ukrainian)"))
    name_en = models.CharField(max_length=100, verbose_name=_("Name (English)"))

    slug = models.SlugField(max_length=100, unique=True)

    description_uk = models.TextField(blank=True, verbose_name=_("Description (Ukrainian)"))
    description_en = models.TextField(blank=True, verbose_name=_("Description (English)"))

    is_active = models.BooleanField(default=True, verbose_name=_("Active"))
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        language = get_language()
        return self.name_en if language and language.startswith("en") else self.name_uk

class ExperiencePost(models.Model):
    class PostType(models.TextChoices):
        QUESTION = "question", _("Question")
        ADVICE = "advice", _("Advice")
        EXPERIENCE = "experience", _("Experience")

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="experience_posts",
    )
    farm = models.ForeignKey(
        "farms.Farm",
        on_delete=models.CASCADE,
        related_name="experience_posts",
        verbose_name=_("Farm"),
    )
    category = models.ForeignKey(
        ExperienceCategory,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="posts",
        verbose_name=_("Category"),
    )
    post_type = models.CharField(
        max_length=20,
        choices=PostType.choices,
        default=PostType.EXPERIENCE,
    )
    title = models.CharField(max_length=200, verbose_name=_("Title"))
    text = models.TextField(verbose_name=_("Text"))
    moderation_status = models.CharField(
        max_length=20,
        choices=ModerationStatus.choices,
        default=ModerationStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


class Comment(models.Model):
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feedback_comments",
    )
    idea = models.ForeignKey(
        Idea,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments",
    )
    experience_post = models.ForeignKey(
        ExperiencePost,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="comments",
    )
    text = models.TextField(verbose_name=_("Comment"))
    moderation_status = models.CharField(
        max_length=20,
        choices=ModerationStatus.choices,
        default=ModerationStatus.PENDING,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.author}: {self.text[:40]}"

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(idea__isnull=False, experience_post__isnull=True)
                    | models.Q(idea__isnull=True, experience_post__isnull=False)
                ),
                name="comment_exactly_one_target",
            )
        ]
class Vote(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feedback_votes",
    )
    idea = models.ForeignKey(
        Idea,
        on_delete=models.CASCADE,
        related_name="votes",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "idea"],
                name="unique_user_idea_vote",
            )
        ]


class ProblemReply(models.Model):
    report = models.ForeignKey(
        ProblemReport,
        on_delete=models.CASCADE,
        related_name="replies",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="problem_replies",
    )
    text = models.TextField(verbose_name=_("Reply"))
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Reply to #{self.report_id}"


class ModerationLog(models.Model):
    class Action(models.TextChoices):
        SUBMITTED = "submitted", _("Submitted")
        APPROVED = "approved", _("Approved")
        REJECTED = "rejected", _("Rejected")
        HIDDEN = "hidden", _("Hidden")
        EDITED = "edited", _("Edited")
        RESTRICTION_CREATED = "restriction_created", _("Restriction created")
        RESTRICTION_REVOKED = "restriction_revoked", _("Restriction revoked")
        RESTRICTION_EXPIRED = "restriction_expired", _("Restriction expired")

    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="feedback_moderation_actions",
        verbose_name=_("Actor"),
    )
    content_type = models.ForeignKey(
        ContentType,
        on_delete=models.PROTECT,
        verbose_name=_("Content type"),
    )
    object_id = models.PositiveIntegerField(
        verbose_name=_("Object ID"),
    )
    content_object = GenericForeignKey("content_type", "object_id")

    action = models.CharField(
        max_length=50,
        choices=Action.choices,
        verbose_name=_("Action"),
    )
    reason = models.TextField(blank=True, verbose_name=_("Reason"))
    old_value = models.JSONField(null=True, blank=True, verbose_name=_("Old value"))
    new_value = models.JSONField(null=True, blank=True, verbose_name=_("New value"))
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.action} — {self.content_type} #{self.object_id}"

class FeedbackRestriction(models.Model):
    class Scope(models.TextChoices):
        REVIEWS = "reviews", _("Reviews")
        IDEAS = "ideas", _("Ideas")
        PROBLEMS = "problems", _("Problems")
        COMMUNITY = "community", _("Community")
        ALL = "all", _("All Feedback")

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="feedback_restrictions",
    )
    scope = models.CharField(
        max_length=20,
        choices=Scope.choices,
    )
    reason = models.TextField()

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="created_feedback_restrictions",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    starts_at = models.DateTimeField(default=timezone.now)
    expires_at = models.DateTimeField(null=True, blank=True)

    revoked_at = models.DateTimeField(null=True, blank=True)
    revoked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="revoked_feedback_restrictions",
    )

    def __str__(self):
        return f"{self.user} — {self.scope}"

    @property
    def is_active(self):
        now = timezone.now()
        return (
            self.revoked_at is None
            and self.starts_at <= now
            and (self.expires_at is None or self.expires_at > now)
        )
    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=(
                    models.Q(expires_at__isnull=True)
                    | models.Q(expires_at__gt=models.F("starts_at"))
                ),
                name="feedback_restriction_valid_dates",
                ),
        ]
