from django.urls import path
from . import views

urlpatterns = [
    path("", views.feedback_home, name="feedback"),
    path("reviews/", views.reviews, name="reviews"),
    path("helpdesk/", views.helpdesk, name="helpdesk"),
]
