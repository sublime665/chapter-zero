
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse

from .models import Story, Scene
from .ai import (
    generate_opening_scene,
    generate_next_scene,
    generate_story_conclusion,
    generate_story_continuation,
)


@login_required
def story_list(request):
    stories = Story.objects.filter(
        user=request.user
    ).order_by("-updated_at")

    return render(request, "stories/story_list.html", {
        "stories": stories
    })


@login_required
def create_story(request):
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        genre = request.POST.get("genre", "")
        tone = request.POST.get("tone", "")
        premise = request.POST.get("premise", "").strip()

        character_name = request.POST.get("character_name", "").strip()
        character_age = request.POST.get("character_age", "")
        character_gender = request.POST.get("character_gender", "")
        character_personality = request.POST.get(
            "character_personality", ""
        ).strip()
        character_background = request.POST.get(
            "character_background", ""
        ).strip()

        valid_genres = dict(Story.GENRE_CHOICES)
        valid_genders = dict(Story.GENDER_CHOICES)

        if not all([
            title,
            genre,
            tone,
            character_name,
            character_age,
            character_gender,
            character_personality,
            character_background
        ]):
            messages.error(
                request,
                "Please complete all required fields."
            )
            return redirect("create_story")

        if genre not in valid_genres:
            messages.error(request, "Please select a valid genre.")
            return redirect("create_story")

        if character_gender not in valid_genders:
            messages.error(request, "Please select a valid gender.")
            return redirect("create_story")

        try:
            character_age = int(character_age)
        except ValueError:
            messages.error(request, "Please enter a valid character age.")
            return redirect("create_story")

        if character_age < 1 or character_age > 120:
            messages.error(
                request,
                "Character age must be between 1 and 120."
            )
            return redirect("create_story")

        story = Story.objects.create(
            user=request.user,
            title=title,
            genre=genre,
            tone=tone,
            premise=premise,
            character_name=character_name,
            character_age=character_age,
            character_gender=character_gender,
            character_personality=character_personality,
            character_background=character_background
        )

        try:
            narrative, choices = generate_opening_scene(story)

            Scene.objects.create(
                story=story,
                scene_number=1,
                narrative=narrative,
                choices=choices
            )

            story.current_scene = 1
            story.save(update_fields=["current_scene"])

            messages.success(
                request,
                "Your story and opening scene have been generated!"
            )

            # Successful creation sends the user to My Stories.
            return redirect("/stories/")

        except Exception as e:
            print("GEMINI ERROR:", str(e))

            messages.warning(
                request,
                "Your story was saved, but the AI could not generate "
                "its opening scene. Please try again."
            )

            return redirect("create_story")

    return render(request, "stories/create_story.html")


@login_required
def story_detail(request, story_id):
    story = get_object_or_404(
        Story,
        id=story_id,
        user=request.user
    )

    scenes = story.scenes.all()

    return render(request, "stories/story_detail.html", {
        "story": story,
        "scenes": scenes
    })


@login_required
def make_choice(request, story_id, scene_id):
    if request.method != "POST":
        return JsonResponse(
            {"error": "Invalid request method."},
            status=405
        )

    story = get_object_or_404(
        Story,
        id=story_id,
        user=request.user
    )

    if story.status == "completed":
        return JsonResponse(
            {"error": "This story has already been completed."},
            status=400
        )

    scene = get_object_or_404(
        Scene,
        id=scene_id,
        story=story
    )

    latest_scene = story.scenes.order_by("-scene_number").first()

    if latest_scene is None or latest_scene.id != scene.id:
        return JsonResponse(
            {"error": "That scene is no longer active."},
            status=400
        )

    if scene.selected_choice:
        return JsonResponse(
            {"error": "You have already made this decision."},
            status=400
        )

    selected_choice = request.POST.get("choice", "").strip()

    if selected_choice not in scene.choices:
        return JsonResponse(
            {"error": "Please select a valid choice."},
            status=400
        )

    try:
        narrative, choices = generate_next_scene(
            story,
            selected_choice
        )

        next_scene_number = scene.scene_number + 1

        next_scene = Scene.objects.create(
            story=story,
            scene_number=next_scene_number,
            narrative=narrative,
            choices=choices
        )

        scene.selected_choice = selected_choice
        scene.save(update_fields=["selected_choice"])

        story.current_scene = next_scene_number
        story.save(update_fields=["current_scene", "updated_at"])

        return JsonResponse({
            "success": True,
            "selected_choice": selected_choice,
            "scene_id": next_scene.id,
            "scene_number": next_scene_number,
            "narrative": narrative,
            "choices": choices
        })

    except Exception as e:
        print("GEMINI CONTINUATION ERROR:", str(e))

        return JsonResponse(
            {
                "error": "The next scene could not be generated. Please try again."
            },
            status=500
        )


@login_required
def conclude_story(request, story_id):
    if request.method != "POST":
        return redirect("story_detail", story_id=story_id)

    story = get_object_or_404(
        Story,
        id=story_id,
        user=request.user
    )

    if story.status != "in_progress":
        messages.warning(
            request,
            "This story has already been concluded."
        )
        return redirect("story_detail", story_id=story.id)

    try:
        # Ask Gemini to write the actual ending.
        narrative = generate_story_conclusion(story)

        latest_scene = story.scenes.order_by(
            "-scene_number"
        ).first()

        next_scene_number = (
            latest_scene.scene_number + 1 if latest_scene else 1
        )

        # Save the conclusion as the final scene.
        Scene.objects.create(
            story=story,
            scene_number=next_scene_number,
            narrative=narrative,
            choices=[]
        )

        # Only mark completed after the ending is successfully saved.
        story.current_scene = next_scene_number
        story.status = "completed"

        story.save(update_fields=[
            "current_scene",
            "status",
            "updated_at"
        ])

        messages.success(
            request,
            "Gemini has written the conclusion to your story!"
        )

    except Exception as e:
        print("GEMINI CONCLUSION ERROR:", str(e))

        messages.error(
            request,
            "Gemini couldn't generate your conclusion. "
            "Your story has not been marked completed. Please try again."
        )

    return redirect("story_detail", story_id=story.id)


@login_required
def continue_story(request, story_id):
    if request.method != "POST":
        return redirect("story_detail", story_id=story_id)

    story = get_object_or_404(
        Story,
        id=story_id,
        user=request.user
    )

    if story.status != "completed":
        messages.warning(
            request,
            "This story is already in progress."
        )
        return redirect("story_detail", story_id=story.id)

    try:
        # Generate a new chapter using the entire story history.
        narrative, choices = generate_story_continuation(story)

        latest_scene = story.scenes.order_by(
            "-scene_number"
        ).first()

        next_scene_number = (
            latest_scene.scene_number + 1 if latest_scene else 1
        )

        # Save the new continuation scene.
        Scene.objects.create(
            story=story,
            scene_number=next_scene_number,
            narrative=narrative,
            choices=choices
        )

        # Reopen the story after the new scene is saved.
        story.current_scene = next_scene_number
        story.status = "in_progress"

        story.save(update_fields=[
            "current_scene",
            "status",
            "updated_at"
        ])

        messages.success(
            request,
            "Gemini has continued your story! A new chapter begins."
        )

    except Exception as e:
        print("GEMINI STORY CONTINUATION ERROR:", str(e))

        messages.error(
            request,
            "Gemini couldn't continue your story. "
            "Your story remains completed. Please try again."
        )

    return redirect("story_detail", story_id=story.id)


@login_required
def delete_story(request, story_id):
    if request.method == "POST":
        story = get_object_or_404(
            Story,
            id=story_id,
            user=request.user
        )

        story.delete()

        messages.success(request, "Your story has been deleted.")

        return redirect("story_list")

    return redirect("story_detail", story_id=story_id)
