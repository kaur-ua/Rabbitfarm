
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from datetime import timedelta

from .models import FeedbackRestriction, ModerationLog, Review, ProblemReport
from .services import get_active_restriction, log_moderation_action
from django.urls import reverse


User = get_user_model()


class ActiveRestrictionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            password="testpass123",
        )

    def create_restriction(self, **kwargs):
        defaults = {
            "user": self.user,
            "scope": FeedbackRestriction.Scope.REVIEWS,
            "reason": "Test restriction",
        }
        defaults.update(kwargs)
        return FeedbackRestriction.objects.create(**defaults)

    def test_finds_active_section_restriction(self):
        restriction = self.create_restriction()

        result = get_active_restriction(
            self.user,
            FeedbackRestriction.Scope.REVIEWS,
        )

        self.assertEqual(result, restriction)

    def test_finds_global_restriction(self):
        restriction = self.create_restriction(
            scope=FeedbackRestriction.Scope.ALL,
        )

        result = get_active_restriction(
            self.user,
            FeedbackRestriction.Scope.REVIEWS,
        )

        self.assertEqual(result, restriction)

    def test_ignores_other_section_restriction(self):
        self.create_restriction(
            scope=FeedbackRestriction.Scope.IDEAS,
        )

        result = get_active_restriction(
            self.user,
            FeedbackRestriction.Scope.REVIEWS,
        )

        self.assertIsNone(result)

    def test_ignores_future_restriction(self):
        self.create_restriction(
            starts_at=timezone.now() + timedelta(days=1),
        )

        result = get_active_restriction(
            self.user,
            FeedbackRestriction.Scope.REVIEWS,
        )

        self.assertIsNone(result)

    def test_ignores_expired_restriction(self):
        self.create_restriction(
            starts_at=timezone.now() - timedelta(days=2),
            expires_at=timezone.now() - timedelta(days=1),
        )

        result = get_active_restriction(
            self.user,
            FeedbackRestriction.Scope.REVIEWS,
        )

        self.assertIsNone(result)

    def test_ignores_revoked_restriction(self):
        self.create_restriction(
            revoked_at=timezone.now(),
        )

        result = get_active_restriction(
            self.user,
            FeedbackRestriction.Scope.REVIEWS,
        )

        self.assertIsNone(result)


class ModerationLogTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="moderator",
            password="testpass123",
        )
        self.review = Review.objects.create(
            author=self.user,
            rating=5,
            text="Test review",
        )

    def test_creates_moderation_log_entry(self):
        log = log_moderation_action(
            obj=self.review,
            action=ModerationLog.Action.APPROVED,
            actor=self.user,
            reason="Test approval",
            old_value={"moderation_status": "pending"},
            new_value={"moderation_status": "approved"},
        )

        self.assertEqual(log.actor, self.user)
        self.assertEqual(log.content_object, self.review)
        self.assertEqual(log.action, ModerationLog.Action.APPROVED)
        self.assertEqual(log.reason, "Test approval")
        self.assertEqual(
            log.old_value,
            {"moderation_status": "pending"},
        )
        self.assertEqual(
            log.new_value,
            {"moderation_status": "approved"},
        )

class ReviewPageRestrictionTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="reviewuser",
            password="testpass123",
        )
        self.client.force_login(self.user)
        self.url = reverse("reviews")

    def test_user_without_restriction_can_submit_review(self):
        response = self.client.post(
            self.url,
            {"rating": "5", "text": "Great product!"},
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Review.objects.count(), 1)
        self.assertEqual(Review.objects.first().author, self.user)

    def test_section_restriction_blocks_review_submission(self):
        FeedbackRestriction.objects.create(
            user=self.user,
            scope=FeedbackRestriction.Scope.REVIEWS,
            reason="Test restriction",
        )

        response = self.client.post(
            self.url,
            {"rating": "5", "text": "Great product!"},
            follow=True,
        )

        self.assertEqual(Review.objects.count(), 0)
        self.assertTrue(
            any(response.context["messages"])
        )

    def test_global_restriction_blocks_review_submission(self):
        FeedbackRestriction.objects.create(
            user=self.user,
            scope=FeedbackRestriction.Scope.ALL,
            reason="Global restriction",
        )

        response = self.client.post(
            self.url,
            {"rating": "5", "text": "Great product!"},
            follow=True,
        )

        self.assertEqual(Review.objects.count(), 0)
        self.assertTrue(
            any(response.context["messages"])
        )

class HelpdeskTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="helpdeskuser",
            password="testpass123",
        )
        self.client.force_login(self.user)
        self.url = reverse("helpdesk")

    def test_helpdesk_page_loads(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)

    def test_user_can_submit_problem_report(self):
        response = self.client.post(
            self.url,
            {
                "category": ProblemReport.Category.OTHER,
                "title": "Test request",
                "description": "This is a test request.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(ProblemReport.objects.count(), 1)

        report = ProblemReport.objects.first()
        self.assertEqual(report.author, self.user)
        self.assertEqual(report.title, "Test request")
        self.assertEqual(report.status, ProblemReport.Status.NEW)

    def test_problems_restriction_blocks_submission(self):
        FeedbackRestriction.objects.create(
            user=self.user,
            scope=FeedbackRestriction.Scope.PROBLEMS,
            reason="Test restriction",
        )

        response = self.client.post(
            self.url,
            {
                "category": ProblemReport.Category.OTHER,
                "title": "Blocked request",
                "description": "This should not be saved.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(ProblemReport.objects.count(), 0)

    def test_global_restriction_blocks_submission(self):
        FeedbackRestriction.objects.create(
            user=self.user,
            scope=FeedbackRestriction.Scope.ALL,
            reason="Global restriction",
        )

        response = self.client.post(
            self.url,
            {
                "category": ProblemReport.Category.OTHER,
                "title": "Blocked request",
                "description": "This should not be saved.",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(ProblemReport.objects.count(), 0)