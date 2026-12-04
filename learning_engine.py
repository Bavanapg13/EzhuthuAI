
import regex
import unicodedata
from collections import Counter
from datetime import datetime


PRACTICE_BANK = {
    "ழ": ["தமிழ்", "மழை", "வாழ்க்கை", "அழகு", "விழா"],
    "ள": ["பள்ளி", "விளக்கு", "உள்ளம்", "வளம்"],
    "ல": ["கல்வி", "நிலவு", "மலர்", "உலகம்"],
    "ற": ["முயற்சி", "வெற்றி", "அறிவு", "காற்று"],
    "ர": ["மரம்", "இரவு", "கரம்", "அரசு"],
    "ண": ["மண்", "கண்", "வணக்கம்", "மணி"],
    "ன": ["தேன்", "மான்", "மனிதன்", "நான்"],
    "ந": ["நன்றி", "நிலம்", "நம்பிக்கை", "நண்பன்"],
    " vowel": ["அம்மா", "ஆடு", "இலை", "ஈட்டி", "ஊர்"],
    "spacing": [
        "தமிழ் மொழி",
        "இனிய காலை",
        "நல்ல நண்பன்",
        "அழகான உலகம்"
    ],
    "general": [
        "அன்பு", "கல்வி", "அறிவு",
        "முயற்சி", "வெற்றி", "நம்பிக்கை"
    ]
}

EXERCISES = {
    "Beginner": [
        "அன்பு",
        "கல்வி",
        "மரம்",
        "மழை",
        "அறிவு",
        "வெற்றி"
    ],
    "Intermediate": [
        "தமிழ் மொழி",
        "இனிய காலை",
        "நல்ல நண்பன்",
        "கல்வியே செல்வம்",
        "அழகான உலகம்"
    ],
    "Advanced": [
        "நான் தமிழ் படிக்கிறேன்",
        "முயற்சி திருவினையாக்கும்",
        "உழைப்பே உயர்வுக்கு வழி",
        "அறிவே மனிதனின் மிகப்பெரிய செல்வம்"
    ]
}

VOWEL_SIGNS = set("ாிீுூெேைொோௌ்")

CONFUSION_GROUPS = [
    set("லளழ"),
    set("ரற"),
    set("நணன")
]


def normalize(text):
    text = unicodedata.normalize("NFC", str(text))
    return " ".join(text.split())


def graphemes(text):
    return regex.findall(r"\X", normalize(text))


def edit_alignment(reference, prediction):

    a = graphemes(reference)
    b = graphemes(prediction)

    n, m = len(a), len(b)

    dp = [[0] * (m + 1) for _ in range(n + 1)]

    for i in range(n + 1):
        dp[i][0] = i

    for j in range(m + 1):
        dp[0][j] = j

    for i in range(1, n + 1):
        for j in range(1, m + 1):

            cost = int(a[i - 1] != b[j - 1])

            dp[i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j - 1] + cost
            )

    errors = []
    i, j = n, m

    while i > 0 or j > 0:

        if i > 0 and j > 0:

            cost = int(a[i - 1] != b[j - 1])

            if dp[i][j] == dp[i - 1][j - 1] + cost:

                if cost:
                    errors.append({
                        "type": "Substitution",
                        "expected": a[i - 1],
                        "observed": b[j - 1]
                    })

                i -= 1
                j -= 1
                continue

        if i > 0 and dp[i][j] == dp[i - 1][j] + 1:

            errors.append({
                "type": "Missing",
                "expected": a[i - 1],
                "observed": ""
            })

            i -= 1

        else:

            errors.append({
                "type": "Extra",
                "expected": "",
                "observed": b[j - 1]
            })

            j -= 1

    errors.reverse()

    return dp[n][m], errors


def classify_error(error):

    expected = error["expected"]
    observed = error["observed"]

    if expected == " " or observed == " ":
        return "Word spacing", "spacing"

    for group in CONFUSION_GROUPS:

        if (
            any(c in group for c in expected)
            and any(c in group for c in observed)
        ):
            key = next(
                (c for c in expected if c in group),
                "general"
            )

            return "Similar Tamil letters", key

    if expected and observed:

        base_expected = "".join(
            c for c in expected if c not in VOWEL_SIGNS
        )

        base_observed = "".join(
            c for c in observed if c not in VOWEL_SIGNS
        )

        if base_expected == base_observed:
            return "Vowel sign or pulli", " vowel"

    for character in expected:

        if character in PRACTICE_BANK:
            return "Character practice", character

    return "General writing practice", "general"


def analyze(reference, transcription):

    reference = normalize(reference)
    transcription = normalize(transcription)

    if not reference:
        raise ValueError("Reference text cannot be empty.")

    if len(graphemes(reference)) > 500:
        raise ValueError("Use a reference of up to 500 characters.")

    if len(graphemes(transcription)) > 500:
        raise ValueError("Use a transcription of up to 500 characters.")

    distance, errors = edit_alignment(
        reference, transcription
    )

    total = len(graphemes(reference))

    error_rate = distance / max(total, 1) * 100

    accuracy = max(0, 100 - error_rate)

    categories = Counter()
    practice_keys = Counter()

    for error in errors:

        category, key = classify_error(error)

        error["category"] = category

        categories[category] += 1
        practice_keys[key] += 1

    recommendations = []

    for key, _ in practice_keys.most_common():

        recommendations.extend(
            PRACTICE_BANK.get(
                key, PRACTICE_BANK["general"]
            )
        )

    recommendations = list(
        dict.fromkeys(recommendations)
    )[:10]

    if not recommendations:
        recommendations = PRACTICE_BANK["general"][:5]

    feedback = []

    if accuracy == 100:
        feedback.append(
            "Excellent! Your confirmed transcription "
            "matches the reference."
        )

    elif accuracy >= 80:
        feedback.append(
            "Good progress. Focus on the highlighted differences."
        )

    else:
        feedback.append(
            "Practise shorter words and repeat the difficult letters."
        )

    if categories.get("Word spacing"):
        feedback.append(
            "Leave a consistent space between Tamil words."
        )

    if categories.get("Similar Tamil letters"):
        feedback.append(
            "Practise distinguishing similar Tamil letters "
            "such as ல, ள, ழ and ர, ற."
        )

    if categories.get("Vowel sign or pulli"):
        feedback.append(
            "Pay attention to vowel signs and the pulli mark."
        )

    return {
        "reference": reference,
        "transcription": transcription,
        "accuracy": round(accuracy, 2),
        "grapheme_error_rate": round(error_rate, 2),
        "total_characters": total,
        "total_errors": distance,
        "errors": errors,
        "categories": dict(categories),
        "recommendations": recommendations,
        "feedback": feedback,
        "timestamp": datetime.now().isoformat(
            timespec="seconds"
        )
    }


def recommend_level(history):

    if not history:
        return "Beginner"

    recent = history[-3:]

    average = sum(
        item["accuracy"] for item in recent
    ) / len(recent)

    if len(history) >= 3 and average >= 90:
        return "Advanced"

    if average >= 75:
        return "Intermediate"

    return "Beginner"


def next_exercise(history):

    level = recommend_level(history)

    exercises = EXERCISES[level]

    index = len(history) % len(exercises)

    return level, exercises[index]


def progress_summary(history):

    if not history:
        return {
            "attempts": 0,
            "average_accuracy": 0,
            "best_accuracy": 0,
            "improvement": 0,
            "level": "Beginner"
        }

    scores = [item["accuracy"] for item in history]

    return {
        "attempts": len(scores),
        "average_accuracy": round(
            sum(scores) / len(scores), 2
        ),
        "best_accuracy": max(scores),
        "improvement": round(
            scores[-1] - scores[0], 2
        ),
        "level": recommend_level(history)
    }
