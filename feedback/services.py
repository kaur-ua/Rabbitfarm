from django.contrib.contenttypes.models import ContentType
from django.db import models
from django.utils import timezone

from .models import FeedbackRestriction, ModerationLog


def get_active_restriction(user, scope):
    return (
        FeedbackRestriction.objects
        .filter(
            user=user,
            scope__in=[scope, FeedbackRestriction.Scope.ALL],
            revoked_at__isnull=True,
            starts_at__lte=timezone.now(),
        )
        .filter(
            models.Q(expires_at__isnull=True)
            | models.Q(expires_at__gt=timezone.now())
        )
        .order_by("-created_at")
        .first()
    )


def log_moderation_action(
    obj,
    action,
    actor=None,
    reason="",
    old_value=None,
    new_value=None,
):
    content_type = ContentType.objects.get_for_model(obj)

    return ModerationLog.objects.create(
        actor=actor,
        content_type=content_type,
        object_id=obj.pk,
        action=action,
        reason=reason,
        old_value=old_value,
        new_value=new_value,
    )