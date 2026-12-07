
import json
from django.conf import settings
from google import genai


def get_pronouns(story):
    pronouns = {
        "male": "he/him",
        "female": "she/her",
        "non_binary": "they/them",
        "other": "they/them",
        "prefer_not_to_say": "they/them",
    }

    return pronouns.get(story.character_gender, "they/them")


def parse_story_response(output):
    output = output.strip()

    if output.startswith("```"):
        output = output.split("\n", 1)[1]
        output = output.rsplit("```", 1)[0].strip()

    data = json.loads(output)

    narrative = data.get("narrative")
    choices = data.get("choices")

    if not isinstance(narrative, str) or not narrative.strip():
        raise ValueError("Gemini returned an empty story scene.")

    if not isinstance(choices, list) or len(choices) != 3:
        raise ValueError("Gemini did not return exactly three choices.")

    if not all(
        isinstance(choice, str) and choice.strip()
        for choice in choices
    ):
        raise ValueError("Gemini returned an invalid choice.")

    return narrative, choices


def parse_conclusion_response(output):
    output = output.strip()

    if output.startswith("```"):
        output = output.split("\n", 1)[1]
        output = output.rsplit("```", 1)[0].strip()

    data = json.loads(output)
    narrative = data.get("narrative")

    if not isinstance(narrative, str) or not narrative.strip():
        raise ValueError("Gemini returned an empty conclusion.")

    return narrative


def get_story_history(story):
    story_history = ""

    for scene in story.scenes.order_by("scene_number"):
        story_history += f"\nSCENE {scene.scene_number}:\n"
        story_history += scene.narrative + "\n"

        if scene.selected_choice:
            story_history += (
                f"PLAYER DECISION: {scene.selected_choice}\n"
            )

    return story_history


def generate_opening_scene(story):
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    pronouns = get_pronouns(story)

    prompt = f"""
You are the narrator of Chapter Zero, an interactive fiction game.

Write entirely in THIRD PERSON.
Use the protagonist's name and these pronouns consistently: {pronouns}.
Never address the reader as you.

Genre: {story.get_genre_display()}
Atmosphere: {story.tone}
Premise: {story.premise}

Character:
Name: {story.character_name}
Age: {story.character_age}
Gender: {story.character_gender}
Pronouns: {pronouns}
Personality: {story.character_personality}
Background: {story.character_background}

Genre guidance:
- Fantasy: Magic, adventure, imaginative worlds.
- Horror: Suspense, fear, unsettling situations.
- Romance: Relationships, chemistry, attraction, emotional connections.
- Slice of Life: Everyday experiences, friendships, personal growth.
- Mystery: Clues, secrets, uncovering the truth.
- Post-Apocalyptic: Survival and life after civilization.
- Drama: Emotional conflict and difficult decisions.

Write approximately 250-350 words.
End with a meaningful decision.

Provide exactly 3 choices.

Return ONLY valid JSON:
{{
    "narrative": "Opening scene",
    "choices": [
        "First choice",
        "Second choice",
        "Third choice"
    ]
}}
"""

    response = client.interactions.create(
        model=settings.GEMINI_MODEL,
        input=prompt
    )

    return parse_story_response(response.output_text)


def generate_next_scene(story, selected_choice):
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    pronouns = get_pronouns(story)
    story_history = get_story_history(story)

    prompt = f"""
You are the narrator of Chapter Zero.

Continue this interactive story based on the protagonist's decision.

NARRATIVE RULES:
- Write entirely in THIRD PERSON.
- Use the protagonist's name and these pronouns consistently: {pronouns}.
- Never address the reader as you.
- Remember previous events and decisions.
- Show the consequences of the latest choice.
- Keep the story immersive and consistent.

Story: {story.title}
Genre: {story.get_genre_display()}
Atmosphere: {story.tone}
Premise: {story.premise}

Protagonist:
Name: {story.character_name}
Age: {story.character_age}
Gender: {story.character_gender}
Pronouns: {pronouns}
Personality: {story.character_personality}
Background: {story.character_background}

PREVIOUS STORY:
{story_history}

LATEST DECISION:
{selected_choice}

Write the next scene in approximately 250-350 words.
Continue naturally from the previous scene.
End with another meaningful decision.

Provide exactly 3 new choices.

Return ONLY valid JSON:
{{
    "narrative": "Next scene",
    "choices": [
        "First choice",
        "Second choice",
        "Third choice"
    ]
}}
"""

    response = client.interactions.create(
        model=settings.GEMINI_MODEL,
        input=prompt
    )

    return parse_story_response(response.output_text)


def generate_story_conclusion(story):
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    pronouns = get_pronouns(story)
    story_history = get_story_history(story)

    prompt = f"""
You are the narrator of Chapter Zero, an interactive fiction game.

Write the FINAL CONCLUSION to this story.

STORY RULES:
- Write entirely in THIRD PERSON.
- Use the protagonist's name and these pronouns consistently: {pronouns}.
- Never address the reader as you.
- Remember all previous events and player decisions.
- Resolve the main conflict or central storyline.
- Give the protagonist a meaningful, emotionally satisfying ending.
- Make the ending appropriate to the genre and atmosphere.
- Do not introduce a new major unresolved conflict.
- Do not include choices, questions, or prompts to continue.
- Do not simply summarize the previous scenes. Write an actual final scene.
- The ending may be happy, tragic, bittersweet, mysterious, or open-ended
  in an emotionally complete way, depending on the story.

Story: {story.title}
Genre: {story.get_genre_display()}
Atmosphere: {story.tone}
Premise: {story.premise}

Protagonist:
Name: {story.character_name}
Age: {story.character_age}
Gender: {story.character_gender}
Pronouns: {pronouns}
Personality: {story.character_personality}
Background: {story.character_background}

COMPLETE STORY HISTORY:
{story_history}

Write approximately 300-450 words.

Return ONLY valid JSON:
{{
    "narrative": "The final scene and conclusion of the story."
}}
"""

    response = client.interactions.create(
        model=settings.GEMINI_MODEL,
        input=prompt
    )

    return parse_conclusion_response(response.output_text)


def generate_story_continuation(story):
    client = genai.Client(api_key=settings.GEMINI_API_KEY)
    pronouns = get_pronouns(story)
    story_history = get_story_history(story)

    prompt = f"""
You are the narrator of Chapter Zero, an interactive fiction game.

The player has chosen to continue a story that previously reached
an ending. Write a NEW chapter that continues the protagonist's journey.

CONTINUATION RULES:
- Write entirely in THIRD PERSON.
- Use the protagonist's name and these pronouns consistently: {pronouns}.
- Never address the reader as you.
- Treat the previous ending as established history.
- Do not erase, contradict, or ignore the previous ending.
- Build on the protagonist's experiences and decisions.
- Introduce a fresh development, challenge, mystery, relationship,
  opportunity, or conflict.
- Make the continuation feel natural rather than restarting the story.
- Preserve the established genre, atmosphere, and character personality.
- End with a meaningful decision.

Story: {story.title}
Genre: {story.get_genre_display()}
Atmosphere: {story.tone}
Premise: {story.premise}

Protagonist:
Name: {story.character_name}
Age: {story.character_age}
Gender: {story.character_gender}
Pronouns: {pronouns}
Personality: {story.character_personality}
Background: {story.character_background}

COMPLETE STORY HISTORY, INCLUDING THE PREVIOUS ENDING:
{story_history}

Write approximately 250-350 words.
Make this feel like the beginning of a new chapter in the same story.

Provide exactly 3 new choices.

Return ONLY valid JSON:
{{
    "narrative": "The continuation scene",
    "choices": [
        "First choice",
        "Second choice",
        "Third choice"
    ]
}}
"""

    response = client.interactions.create(
        model=settings.GEMINI_MODEL,
        input=prompt
    )

    return parse_story_response(response.output_text)
