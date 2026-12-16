from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from .forms import ReviewForm, ProblemReportForm
from django.core.paginator import Paginator
from .models import (
    FeedbackRestriction,
    ProblemReport,
    Review,
    ModerationStatus,
)
from .services import get_active_restriction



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
