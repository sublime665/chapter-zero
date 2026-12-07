
from django.urls import path
from . import views

urlpatterns = [
    path("", views.story_list, name="story_list"),

    path("create/", views.create_story, name="create_story"),

    path(
        "<int:story_id>/",
        views.story_detail,
        name="story_detail"
    ),

    path(
        "<int:story_id>/scene/<int:scene_id>/choice/",
        views.make_choice,
        name="make_choice"
    ),

    path(
        "<int:story_id>/conclude/",
        views.conclude_story,
        name="conclude_story"
    ),

    path(
        "<int:story_id>/continue/",
        views.continue_story,
        name="continue_story"
    ),

    path(
        "<int:story_id>/delete/",
        views.delete_story,
        name="delete_story"
    ),
]
