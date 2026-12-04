
import unicodedata

PRACTICE_BANK = {
    "லளழ": {
        "letters": ["ல", "ள", "ழ", "ல்", "ள்", "ழ்"],
        "words": [
            "கல்வி", "நிலவு", "மலர்", "உலகம்",
            "பள்ளி", "வளம்", "தமிழ்", "மழை",
            "அழகு", "வாழ்க்கை"
        ],
        "sentences": [
            "கல்வியே செல்வம்.",
            "நிலவு வானில் ஒளிர்கிறது.",
            "பள்ளியில் தமிழ் கற்கிறேன்."
        ],
        "paragraph": (
            "கல்வி நம் வாழ்க்கைக்கு மிகவும் முக்கியமானது. "
            "பள்ளியில் நாம் பல நல்ல விஷயங்களைக் கற்றுக்கொள்கிறோம். "
            "தமிழ் மொழியைத் தெளிவாக எழுதிப் பழகுவோம்."
        ),
        "focus": "Distinguish ல, ள and ழ."
    },

    "ரற": {
        "letters": ["ர", "ற", "ர்", "ற்"],
        "words": [
            "மரம்", "மலர்", "அரசு", "இரவு",
            "அறிவு", "முயற்சி", "வெற்றி", "காற்று"
        ],
        "sentences": [
            "முயற்சி வெற்றியைத் தரும்.",
            "மரம் நமக்கு நிழல் தருகிறது.",
            "அறிவு மனிதனின் செல்வம்."
        ],
        "paragraph": (
            "முயற்சி செய்தால் வெற்றி பெறலாம். "
            "அறிவை வளர்த்துக்கொள்ள தினமும் படிக்க வேண்டும். "
            "மரங்களை வளர்த்து இயற்கையைப் பாதுகாப்போம்."
        ),
        "focus": "Distinguish ர and ற."
    },

    "நணன": {
        "letters": ["ந", "ண", "ன", "ந்", "ண்", "ன்"],
        "words": [
            "நிலவு", "நன்றி", "நம்பிக்கை",
            "மணம்", "கண்", "மண்",
            "மனம்", "மனிதன்", "நண்பன்"
        ],
        "sentences": [
            "நல்ல நண்பன் நமக்குத் துணை.",
            "மலரின் மணம் இனிமையானது.",
            "நம்பிக்கையுடன் முன்னேறுவோம்."
        ],
        "paragraph": (
            "நல்ல நண்பர்கள் நம் வாழ்வில் முக்கியமானவர்கள். "
            "நம்பிக்கையுடன் செயல்பட வேண்டும். "
            "அனைவரிடமும் அன்புடன் நடந்துகொள்வோம்."
        ),
        "focus": "Distinguish ந, ண and ன."
    },

    "vowels": {
        "letters": [
            "க", "கா", "கி", "கீ", "கு", "கூ",
            "கெ", "கே", "கை", "கொ", "கோ", "கௌ"
        ],
        "words": [
            "காலை", "குடை", "கீரை", "கூடை",
            "கை", "கோலம்", "கொடி", "கேள்வி"
        ],
        "sentences": [
            "காலையில் எழுந்து படிப்பேன்.",
            "வீட்டின் முன் கோலம் போடுவோம்.",
            "கேள்வி கேட்டு அறிவை வளர்ப்போம்."
        ],
        "paragraph": (
            "காலையில் எழுந்து பள்ளிக்குச் செல்வேன். "
            "ஆசிரியர் கூறும் பாடங்களைக் கவனமாகக் கேட்பேன். "
            "தினமும் தமிழ் எழுத்துகளை எழுதிப் பழகுவேன்."
        ),
        "focus": "Practise Tamil vowel signs and combinations."
    },

    "spacing": {
        "letters": [],
        "words": [
            "தமிழ் மொழி", "இனிய காலை",
            "நல்ல நண்பன்", "அழகான உலகம்",
            "புதிய புத்தகம்"
        ],
        "sentences": [
            "நான் தமிழ் படிக்கிறேன்.",
            "எனக்குத் தமிழ் மொழி பிடிக்கும்.",
            "நல்ல நண்பர்கள் உதவி செய்வார்கள்."
        ],
        "paragraph": (
            "தமிழ் ஒரு தொன்மையான மொழி. "
            "நாம் தமிழை விரும்பிக் கற்க வேண்டும். "
            "ஒவ்வொரு சொல்லுக்கும் இடையில் "
            "சரியான இடைவெளி விட வேண்டும்."
        ),
        "focus": "Maintain clear spaces between words."
    },

    "general": {
        "letters": ["அ", "ஆ", "இ", "ஈ", "க", "ச", "த", "ப", "ம"],
        "words": [
            "அன்பு", "கல்வி", "அறிவு",
            "முயற்சி", "வெற்றி", "நம்பிக்கை"
        ],
        "sentences": [
            "தமிழ் என் தாய்மொழி.",
            "கல்வியே செல்வம்.",
            "முயற்சி திருவினையாக்கும்."
        ],
        "paragraph": (
            "தமிழ் மொழி மிகவும் இனிமையானது. "
            "தினமும் தமிழ் படிக்கவும் எழுதவும் வேண்டும். "
            "தொடர்ந்து பயிற்சி செய்தால் "
            "நமது எழுதும் திறன் மேம்படும்."
        ),
        "focus": "Improve accurate and consistent Tamil writing."
    }
}


def unique(items):
    return list(dict.fromkeys(items))


def generate_practice_plan(report):

    accuracy = float(report.get("accuracy", 0))
    errors = report.get("errors", [])

    focus_groups = []
    target_letters = []

    reference = str(
        report.get("reference")
        or report.get("reference_text")
        or ""
    )

    for error in errors:

        expected = unicodedata.normalize(
            "NFC",
            str(error.get("expected") or "")
        )

        observed = unicodedata.normalize(
            "NFC",
            str(error.get("observed") or "")
        )

        category = str(
            error.get("category", "")
        ).lower()

        combined = expected + observed

        for item in [expected, observed]:

            if item.strip() and any(
                "\u0B80" <= c <= "\u0BFF"
                for c in item
            ):
                target_letters.append(item)

        matched = False

        if (
            "spacing" in category
            or "space" in category
            or expected == " "
            or observed == " "
        ):
            focus_groups.append("spacing")
            matched = True

        if (
            "vowel" in category
            or "pulli" in category
        ):
            focus_groups.append("vowels")
            matched = True

        for group in ["லளழ", "ரற", "நணன"]:

            expected_group = {
                c for c in expected if c in group
            }

            observed_group = {
                c for c in observed if c in group
            }

            if (
                expected_group
                and observed_group
                and expected_group != observed_group
            ):

                focus_groups.append(group)
                matched = True

        if not matched:
            focus_groups.append("general")

    focus_groups = unique(focus_groups)

    if not focus_groups:
        focus_groups = ["general"]

    letters = unique(target_letters)

    words = list(
        report.get("recommendations", [])
    )

    if reference.strip():
        words.insert(0, reference.strip())

    sentences = []
    paragraphs = []
    focus = []

    if target_letters:

        focus.append(
            "Focus on the following Tamil letter forms: "
            + ", ".join(unique(target_letters))
        )

    for group in focus_groups:

        bank = PRACTICE_BANK[group]

        letters.extend(bank["letters"])
        words.extend(bank["words"])
        sentences.extend(bank["sentences"])
        paragraphs.append(bank["paragraph"])
        focus.append(bank["focus"])

    if target_letters:

        words = unique(words)

        words.sort(
            key=lambda word: (
                word != reference.strip(),
                -sum(
                    letter in word
                    for letter in unique(target_letters)
                )
            )
        )

    if accuracy < 75:

        level = "Foundation"
        word_repetitions = 5
        letter_repetitions = 10
        sentence_repetitions = 3
        paragraph_repetitions = 2

    elif accuracy < 90:

        level = "Improvement"
        word_repetitions = 4
        letter_repetitions = 8
        sentence_repetitions = 3
        paragraph_repetitions = 2

    else:

        level = "Consolidation"
        word_repetitions = 3
        letter_repetitions = 5
        sentence_repetitions = 2
        paragraph_repetitions = 1

    weekly_plan = [
        {
            "day": 1,
            "activity": "Review mistakes and practise target letters.",
            "minutes": 20
        },
        {
            "day": 2,
            "activity": "Repeat targeted practice words.",
            "minutes": 20
        },
        {
            "day": 3,
            "activity": "Practise sentence writing and word spacing.",
            "minutes": 25
        },
        {
            "day": 4,
            "activity": "Write the assigned paragraph carefully.",
            "minutes": 25
        },
        {
            "day": 5,
            "activity": "Revise difficult letters and words.",
            "minutes": 20
        },
        {
            "day": 6,
            "activity": "Write practice sentences without copying.",
            "minutes": 25
        },
        {
            "day": 7,
            "activity": "Upload fresh handwriting and reassess progress.",
            "minutes": 20
        }
    ]

    return {
        "level": level,
        "focus_groups": focus_groups,
        "focus": focus,
        "letters": unique(letters)[:15],
        "words": unique(words)[:12],
        "sentences": unique(sentences)[:6],
        "paragraphs": unique(paragraphs)[:2],
        "letter_repetitions": letter_repetitions,
        "word_repetitions": word_repetitions,
        "sentence_repetitions": sentence_repetitions,
        "paragraph_repetitions": paragraph_repetitions,
        "weekly_plan": weekly_plan,
        "target_accuracy": 90,
        "target_consecutive_attempts": 3
    }
