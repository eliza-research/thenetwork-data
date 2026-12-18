"""Editorial material for fictional member profiles. Never read hidden labels here."""
from birth import SIGNS, choose

# Each creative archetype has a motivation and a way of greeting others.
# Entries are indexed by tropical sign, in zodiac order.
MOTIVES = (
    ("I like being the first to try something, even if I look silly.", "I get restless talking about an idea until somebody tries it.", "I find it easier to start things than to wait for the right moment."),
    ("Little rituals matter to me, especially the ones I can keep on a busy week.", "I love finding one small thing worth doing slowly.", "I'd rather get really good at one thing than collect a dozen hobbies."),
    ("Every new subject sends me down two or three side paths.", "I love bringing a question from one part of my life into another.", "Learning a little about something completely unfamiliar wakes me up."),
    ("I like to remember the small things that make people feel at home.", "It takes me a while to feel at home, so I look out for the new person.", "I like having small traditions to pass along."),
    ("I love the moment when something I've made gets a laugh.", "I take silly creative challenges surprisingly seriously.", "I get a lot of joy out of making an ordinary occasion feel special."),
    ("I enjoy taking something clumsy and making it easier to use.", "Small improvements I can actually see keep me going.", "I tend to get lost in the details, usually the ones you notice on the second try."),
    ("I like finding common ground between people with very different tastes.", "I keep changing my mind because I can see both sides.", "I want everyone to have a say, even if it takes a little longer."),
    ("When something catches my attention I'll stick with it for months.", "I like getting past the easy answer, even on a tiny question.", "I keep coming back to the same puzzle until I understand why it works."),
    ("I like a plan that leaves room for a detour.", "My favorite way to learn a place is to take a different route back.", "I learn a lot when I get a little outside my usual routine."),
    ("I'm happiest working toward something I won't finish for a while.", "I like a project I can build in small pieces over several months.", "A promise on the calendar works much better for me than a burst of inspiration."),
    ("I like putting a familiar thing to an unexpected use.", "I love comparing notes with people who solved the same problem differently.", "I keep trying to find a simpler way for people to share what they know."),
    ("I make up stories to go with things I see from the window.", "A certain sound can bring a whole day back to me.", "I find it easier to describe a memory through color or sound."),
)
FIRST = (
    ("I'll usually get things started with a suggestion.", "I say what I think pretty quickly, then catch up on the introductions."),
    ("I take my time settling in and usually find a comfortable spot to stay.", "People tell me I sound calm even when I'm a little nervous."),
    ("I start by asking a few questions and sometimes forget to introduce myself.", "I'll happily follow a conversation through three changes of subject."),
    ("I tend to offer someone a seat before I do anything else.", "I usually check that everyone has what they need before I settle in."),
    ("I break the ice by telling a story, preferably at my own expense.", "I can be a little theatrical when I'm trying to make someone laugh."),
    ("I usually ask how things work before I join in.", "I'm the person who double-checks the directions on the way in."),
    ("I often ask what everyone else feels like doing first.", "I like to give the quieter person time to finish their thought."),
    ("I listen for a while before I decide what to share.", "I usually start with one question and stay with the answer for a while."),
    ("I'm apt to ask about the most interesting thing you saw on the way over.", "I start a lot of conversations by admitting I've never tried something."),
    ("I usually turn up a few minutes early with a plan.", "I can sound quite serious at first, especially when I'm sorting out the details."),
    ("I'll often come in with a slightly odd question I've been saving up.", "My first contribution is usually an idea for doing things a little differently."),
    ("I'm a bit of a daydreamer until someone starts telling a story.", "I tend to notice the mood of the room before I notice the names."),
)

# A specific, newly stated detail for each original chat interest. Use the source
# interest as the first tag and a more specific second tag for retrieval.
INTERESTS = {
    "ceramics": (1, "handbuilding", "hand-built cups with thumb rests instead of handles"),
    "startups": (9, "product_research", "how small teams decide what to build after their first customer interviews"),
    "hiking": (8, "day_hikes", "short day hikes where there's time to stop and identify trees"),
    "tennis": (0, "rallies", "long tennis rallies where nobody keeps score"),
    "hardware": (10, "repair", "getting old audio equipment working again"),
    "rock_music": (4, "live_recordings", "comparing live rock recordings with the original studio takes"),
    "ai": (10, "model_evaluation", "small tests that show when an AI system is guessing"),
    "film": (11, "film_sound", "films that tell a whole second story through their sound design"),
    "wine": (1, "natural_wine", "how natural winemakers work with different harvests"),
    "board_games": (2, "cooperative_games", "cooperative board games we can learn in a practice round"),
    "volunteering": (3, "neighborhood_projects", "short volunteer projects with a clear neighborhood benefit"),
    "theater": (4, "stagecraft", "how small theaters use light to make one set feel like several places"),
    "yoga": (1, "gentle_yoga", "quiet yoga practices with plenty of time between poses"),
    "chess": (7, "endgames", "chess endgames with surprisingly few pieces left"),
    "climate_tech": (10, "building_energy", "small changes that cut energy use in older buildings"),
    "coffee": (1, "coffee_roasting", "how the same coffee tastes at different roast levels"),
    "painting": (11, "limited_palette", "painting with just three colors and a little white"),
    "philosophy": (6, "everyday_ethics", "ethical puzzles that come up in ordinary life"),
    "electronic_music": (10, "field_recordings", "electronic tracks made with sounds recorded on the street"),
    "pickleball": (0, "doubles", "casual doubles pickleball where teams rotate"),
    "dancing": (4, "social_dance", "social dancing where it's fine to miss a step"),
    "cycling": (8, "bike_routes", "bike routes that stay on quieter streets"),
    "photography": (5, "street_details", "photographing traces of old signs on buildings"),
    "dogs": (3, "dog_behavior", "how dogs use their ears and tails to communicate"),
    "meditation": (7, "walking_meditation", "short walking meditations that fit around ordinary errands"),
    "running": (9, "easy_runs", "easy runs where I can still finish a sentence"),
    "writing": (7, "short_fiction", "short stories told from an unexpected point of view"),
    "jazz": (2, "small_ensembles", "jazz trios that trade the melody between instruments"),
    "parenting": (3, "family_activities", "free local activities that work for families with kids of different ages"),
    "live_music": (4, "opening_acts", "catching the opening set when I go to a show"),
    "cooking": (1, "pantry_cooking", "using what's left in the pantry to make dinner"),
    "gardening": (5, "container_gardening", "growing herbs in small containers"),
    "sailing": (8, "wind", "reading the wind by watching the surface of the water"),
    "climbing": (9, "bouldering", "bouldering problems where foot placement matters more than strength"),
    "urbanism": (6, "pedestrian_design", "how street design changes a walk to the bus stop"),
    "basketball": (0, "pickup_games", "quick half-court pickup games"),
    "books": (11, "short_fiction", "collections where the short stories share a setting"),
    "crypto": (5, "wallet_design", "how wallet interfaces explain transaction fees"),
}

STYLE_SIGNS = {
    "formal": [9, 5, 6], "warm": [3, 6, 1], "emoji-heavy": [4, 8, 11],
    "chatty": [2, 4, 8], "lowercase-casual": [1, 11, 10],
    "terse": [0, 7, 5], "sarcastic": [10, 7, 2],
}


def character(member, interests):
    key = member["id"]
    style = member["profile"]["voice"]["style"]
    all_signs = list(range(12))
    sun = choose(key, "drive", all_signs + [INTERESTS[tag][0] for tag in interests] * 4)
    rising = choose(key, "manner", all_signs + STYLE_SIGNS.get(style, []) * 5)
    return SIGNS[sun], SIGNS[rising], {
        "motivation": choose(key, "motivation", MOTIVES[sun]),
        "firstImpression": choose(key, "first", FIRST[rising]),
    }


TRAITS = {
    "side_by_side": ("I find it easier to talk when my hands have something to do.", "I like doing a small task together while we talk.", "I'd rather work on something side by side while we get acquainted."),
    "slow_introductions": ("I prefer a little time to listen before I tell my own story.", "I need a few minutes to get comfortable around new people.", "I warm up slowly and usually say more the second time."),
    "regular_routine": ("I like having a regular time on the calendar.", "I get to know people best when we have a repeating plan.", "Coming back to the same place each week helps me settle in."),
    "deep_conversation": ("I like staying with one question for a good long while.", "I tend to get into the details of one topic at a time.", "I love a conversation that keeps going where we left off last time."),
    "learning_together": ("I like figuring things out with someone who's also learning.", "I enjoy being a beginner alongside somebody else.", "It helps to try something new with another person who's still learning."),
    "clear_plans": ("I like to agree on a time and a place before I commit.", "A concrete plan with a clear end time works best for me.", "I like knowing what we'll do and roughly how long it'll take."),
}


def interview(member, interests):
    key, profile = member["id"], member["profile"]
    # Leave minors private, and keep some adults with no interview evidence.
    if member["segment"] == "minor" or (not profile["voice"]["samples"] and choose(key, "skip", [0, 1])):
        return [], []
    turn = []
    evidence = []

    def add(question, answer, kind, tags):
        fid = f"{key}:interview:{len(turn) + 1:02d}"
        if profile["voice"]["style"] == "lowercase-casual":
            answer = answer.lower()
        turn.append({"question": question, "answer": answer, "facetId": fid})
        at = 1791824400000  # v1 snapshot
        evidence.append({
            "synthetic": True, "id": fid, "memberId": key, "kind": kind,
            "value": answer, "tags": tags, "scope": "matchable", "provenance": "said",
            "confidence": 0.9, "validFrom": at, "source": "chat", "observedAt": at,
            "inferred": False, "confirmedByMember": True,
        })

    traits = list(TRAITS)
    if "one_to_one" in member["prefs"]["formats"] and len(member["prefs"]["formats"]) == 1:
        traits = ["slow_introductions", "deep_conversation", "side_by_side"]
    tag = choose(key, "social", traits)
    add("What helps you get to know somebody?", choose(key, "trait", TRAITS[tag]), "trait", [tag])

    if interests:
        tag = choose(key, "focus", list(interests))
        _, specific, interest = INTERESTS[tag]
        intro = choose(key, "intro", ("I'm curious about ", "Lately I've been into ", "I keep coming back to ", "I especially like "))
        add(f"What part of {interests[tag]} draws you in?", intro + interest + ".", "interest", [tag, specific])
    return turn, evidence
