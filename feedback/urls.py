from django.urls import path
from . import views

urlpatterns = [
    path("", views.feedback_home, name="feedback"),
    path("reviews/", views.reviews, name="reviews"),
    path("helpdesk/", views.helpdesk, name="helpdesk"),
    path("ideas/", views.ideas, name="ideas"),
    path(
        "ideas/<int:idea_id>/vote/",
        views.vote_idea,
        name="vote_idea",
    ),
    path(
        "ideas/<int:idea_id>/comment/",
        views.add_idea_comment,
        name="add_idea_comment",
    ),
]
