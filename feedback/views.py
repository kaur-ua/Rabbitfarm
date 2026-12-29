from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .forms import (
    ReviewForm,
    ProblemReportForm,
    IdeaForm,
    CommentForm,
    ExperiencePostForm,
)
from django.core.paginator import Paginator
from .models import (
    FeedbackRestriction,
    ProblemReport,
    Review,
    Idea,
    Comment,
    Vote,
    ModerationStatus,
    ExperiencePost,
    ExperienceCategory,
)
from .services import get_active_restriction
from django.db.models import Count, Prefetch



@login_required
def feedback_home(request):
    return render(request, "feedback/home.html")


@login_required
def reviews(request):
    restriction = get_active_restriction(
        request.user,
        FeedbackRestriction.Scope.REVIEWS,
    )

    if request.method == "POST":
        if restriction:
            messages.warning(
                request,
                _("You are currently not allowed to submit reviews."),
            )
            return redirect("reviews")

        form = ReviewForm(request.POST)

        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.save()
            return redirect("reviews")
    else:
        form = ReviewForm()

    reviews = (
        Review.objects
        .filter(moderation_status=ModerationStatus.APPROVED)
        .select_related("author")
        .prefetch_related("author__farms")
        .order_by("-created_at")
    )

    paginator = Paginator(reviews, 10)
    reviews_page = paginator.get_page(request.GET.get("page"))

    for review in reviews_page:
        farms = list(review.author.farms.all())
        review.farm_name = (
            farms[0].name if farms else _("RabbitFarm user")
        )

    return render(request, "feedback/reviews.html", {
        "form": form,
        "reviews": reviews_page,
        "restriction": restriction,
    })

    
@login_required
def helpdesk(request):
    restriction = get_active_restriction(
        request.user,
        FeedbackRestriction.Scope.PROBLEMS,
    )

    if request.method == "POST":
        if restriction:
            messages.warning(
                request,
                _("You are currently not allowed to submit support requests."),
            )
            return redirect("helpdesk")

        form = ProblemReportForm(request.POST)

        if form.is_valid():
            report = form.save(commit=False)
            report.author = request.user
            report.save()
            messages.success(request, _("Your request has been submitted."))
            return redirect("helpdesk")
    else:
        form = ProblemReportForm()

    return render(request, "feedback/helpdesk.html", {
        "form": form,
    })

@login_required
def ideas(request):
    restriction = get_active_restriction(
        request.user,
        FeedbackRestriction.Scope.IDEAS,
    )

    if request.method == "POST":
        if restriction:
            messages.warning(
                request,
                _("You are currently not allowed to submit ideas."),
            )
            return redirect("ideas")

        form = IdeaForm(request.POST)

        if form.is_valid():
            idea = form.save(commit=False)
            idea.author = request.user
            idea.save()
            messages.success(request, _("Your idea has been submitted."))
            return redirect("ideas")
    else:
        form = IdeaForm()

    ideas_list = (
        Idea.objects
        .filter(moderation_status=ModerationStatus.APPROVED)
        .select_related("author")
        .prefetch_related(
            "author__farms",
            Prefetch(
                "comments",
                queryset=Comment.objects.filter(
                    moderation_status=ModerationStatus.APPROVED,
                ).select_related("author").prefetch_related("author__farms"),
                to_attr="approved_comments",
            ),
        )
        .annotate(
            votes_count=Count("votes"),
        )
        .order_by("-created_at")
    )

    paginator = Paginator(ideas_list, 10)
    ideas_page = paginator.get_page(request.GET.get("page"))

    voted_ids = set(
        Vote.objects.filter(
            user=request.user,
            idea__in=ideas_page,
        ).values_list("idea_id", flat=True)
    )

    for idea in ideas_page:
        idea.user_voted = idea.id in voted_ids

    for idea in ideas_page:
        farms = list(idea.author.farms.all())
        idea.farm_name = (
            farms[0].name if farms else _("RabbitFarm user")
        )

    for idea in ideas_page:
        for comment in idea.approved_comments:
            farms = list(comment.author.farms.all())
            comment.farm_name = (
                farms[0].name if farms else _("RabbitFarm user")
            )
    return render(request, "feedback/ideas.html", {
        "form": form,
        "comment_form": CommentForm(),
        "ideas": ideas_page,
        "restriction": restriction,
        })
@login_required
def vote_idea(request, idea_id):
    if request.method != "POST":
        return redirect("ideas")

    idea = get_object_or_404(
        Idea,
        pk=idea_id,
        moderation_status=ModerationStatus.APPROVED,
    )

    vote, created = Vote.objects.get_or_create(
        user=request.user,
        idea=idea,
    )

    if created:
        messages.success(request, _("Your vote has been added."))
    else:
        vote.delete()
        messages.success(request, _("Your vote has been removed."))

    return redirect("ideas")

@login_required
def add_idea_comment(request, idea_id):
    if request.method != "POST":
        return redirect("ideas")

    idea = get_object_or_404(
        Idea,
        pk=idea_id,
        moderation_status=ModerationStatus.APPROVED,
    )

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.idea = idea
        comment.save()

        messages.success(
            request,
            _("Your comment has been submitted for moderation."),
        )
    else:
        messages.error(
            request,
            _("Please enter a valid comment."),
        )

    return redirect("ideas")

@login_required
def experience(request):
    farm = request.user.farms.first()

    if not farm:
        messages.warning(
            request,
            _("Please create your farm profile before publishing."),
        )
        return redirect("farms")

    restriction = get_active_restriction(
        request.user,
        FeedbackRestriction.Scope.COMMUNITY,
    )

    if request.method == "POST":
        if restriction:
            messages.warning(
                request,
                _("You are currently not allowed to publish in the community."),
            )
            return redirect("experience")

        form = ExperiencePostForm(request.POST)

        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.farm = farm
            post.save()

            messages.success(
                request,
                _("Your publication has been submitted for moderation."),
            )
            return redirect("experience")
    else:
        form = ExperiencePostForm()

    posts = (
        ExperiencePost.objects
        .filter(moderation_status=ModerationStatus.APPROVED)
        .select_related("author", "farm", "category")
        .prefetch_related(
            Prefetch(
                "comments",
                queryset=Comment.objects.filter(
                    moderation_status=ModerationStatus.APPROVED
                ).select_related("author").prefetch_related("author__farms"),
                to_attr="approved_comments",
            )
        )
        .order_by("-created_at")
    )

    paginator = Paginator(posts, 10)
    posts_page = paginator.get_page(request.GET.get("page"))
    categories = ExperienceCategory.objects.filter(is_active=True)

    return render(request, "feedback/experience.html", {
        "form": form,
        "comment_form": CommentForm(),
        "categories": categories,
        "posts": posts_page,
        "restriction": restriction,
        "farm": farm,
    })

@login_required
def add_experience_comment(request, post_id):
    if request.method != "POST":
        return redirect("experience")

    post = get_object_or_404(
        ExperiencePost,
        pk=post_id,
        moderation_status=ModerationStatus.APPROVED,
    )

    restriction = get_active_restriction(
        request.user,
        FeedbackRestriction.Scope.COMMUNITY,
    )

    if restriction:
        messages.warning(
            request,
            _("You are currently not allowed to comment in the community."),
        )
        return redirect("experience")

    form = CommentForm(request.POST)

    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.experience_post = post
        comment.save()

        messages.success(
            request,
            _("Your comment has been submitted for moderation."),
        )
    else:
        messages.warning(
            request,
            _("Please enter a valid comment."),
        )

    return redirect("experience")
