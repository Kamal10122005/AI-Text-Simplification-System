
import re
import unicodedata


SUPPORTED_LANGUAGES = {"english", "tamil", "hindi"}


# ---------------------------------------------------------
# MEDICAL ENTITY DICTIONARY
# ---------------------------------------------------------

MEDICAL_ENTITIES = {
    "symptoms": {
        "headache": ["headache", "head pain", "தலைவலி", "सिरदर्द", "सिर में दर्द"],
        "fever": ["fever", "temperature", "காய்ச்சல்", "बुखार"],
        "cough": ["cough", "இருமல்", "खांसी", "खाँसी"],
        "chest pain": ["chest pain", "நெஞ்சு வலி", "மார்பு வலி", "सीने में दर्द", "छाती में दर्द"],
        "breathing difficulty": [
            "difficulty breathing", "shortness of breath",
            "மூச்சுத்திணறல்", "மூச்சு விடுவதில் சிரமம்",
            "साँस लेने में कठिनाई", "सांस लेने में कठिनाई"
        ],
        "vomiting": ["vomiting", "வாந்தி", "उल्टी"],
        "dizziness": ["dizziness", "dizzy", "தலைச்சுற்றல்", "चक्कर"],
        "stomach pain": ["stomach pain", "abdominal pain", "வயிற்று வலி", "पेट दर्द"],
        "diarrhea": ["diarrhea", "diarrhoea", "வயிற்றுப்போக்கு", "दस्त"],
        "fatigue": ["fatigue", "tiredness", "சோர்வு", "थकान"],
        "weakness": ["weakness", "பலவீனம்", "कमजोरी"],
        "swelling": ["swelling", "வீக்கம்", "सूजन"],
        "sore throat": ["sore throat", "தொண்டை வலி", "गले में दर्द"],
        "back pain": ["back pain", "முதுகு வலி", "कमर दर्द"],
        "rash": ["rash", "தோல் தடிப்பு", "चकत्ते"],
    },

    "medical_conditions": {
        "hypertension": [
            "hypertension", "high blood pressure",
            "உயர் இரத்த அழுத்தம்", "உயர் ரத்த அழுத்தம்",
            "उच्च रक्तचाप", "हाई ब्लड प्रेशर"
        ],
        "diabetes": [
            "diabetes", "நீரிழிவு", "சர்க்கரை நோய்",
            "मधुमेह", "डायबिटीज"
        ],
        "asthma": ["asthma", "ஆஸ்துமா", "दमा"],
        "arthritis": ["arthritis", "மூட்டு வாதம்", "गठिया"],
        "pneumonia": ["pneumonia", "நிமோனியா", "निमोनिया"],
        "anemia": ["anemia", "anaemia", "இரத்த சோகை", "खून की कमी", "एनीमिया"],
        "kidney disease": ["kidney disease", "சிறுநீரக நோய்", "गुर्दे की बीमारी"],
        "heart disease": ["heart disease", "இதய நோய்", "हृदय रोग"],
    },

    "medications": {
        "paracetamol": [
            "paracetamol", "acetaminophen",
            "பாராசிட்டமால்", "பாராசிடமால்", "पैरासिटामोल"
        ],
        "insulin": ["insulin", "இன்சுலின்", "इंसुलिन"],
        "metformin": ["metformin", "மெட்ஃபோர்மின்", "मेटफॉर्मिन"],
        "ibuprofen": ["ibuprofen", "இபுபுரோஃபென்", "इबुप्रोफेन"],
        "amoxicillin": ["amoxicillin", "அமோக்ஸிசிலின்", "अमोक्सिसिलिन"],
        "aspirin": ["aspirin", "ஆஸ்பிரின்", "एस्पिरिन"],
        "omeprazole": ["omeprazole", "ஒமேப்ரசோல்", "ओमेप्राज़ोल"],
    }
}


# ---------------------------------------------------------
# DURATION AND DOSAGE PATTERNS
# ---------------------------------------------------------

DURATION_PATTERNS = [
    r"\b\d+\s*(?:days?|weeks?|months?|years?|hours?)\b",
    r"\b(?:one|two|three|four|five|six|seven|eight|nine|ten)\s*(?:days?|weeks?|months?|years?|hours?)\b",
    r"\b(?:since\s+)?yesterday\b",
    r"\b(?:since\s+)?today\b",

    # Tamil
    r"\d+\s*(?:நாட்கள்?|நாளாக|வாரங்கள்?|மாதங்கள்?|ஆண்டுகள்?|மணி நேரம்)",
    r"(?:நேற்று|இன்று)",

    # Hindi
    r"\d+\s*(?:दिन|दिनों|हफ्ते|सप्ताह|महीने|साल|घंटे)",
    r"(?:कल|आज)",
]

DOSAGE_PATTERNS = [
    # English abbreviations
    r"\b\d+(?:\.\d+)?\s*(?:mg|mcg|g|ml|mls|units?|iu|%)(?!\w)",

    # Full English dosage units
    r"\b\d+(?:\.\d+)?\s*(?:milligrams?|micrograms?|grams?|milliliters?)\b",

    # Tamil dosage units
    r"\d+(?:\.\d+)?\s*(?:மி\.?\s*கி|மில்லிகிராம்|மைக்ரோகிராம்|கிராம்|மில்லிலிட்டர்)",

    # Hindi dosage units
    r"\d+(?:\.\d+)?\s*(?:मिलीग्राम|माइक्रोग्राम|ग्राम|मिलीलीटर)",
]


# ---------------------------------------------------------
# NEGATION DETECTION
# ---------------------------------------------------------

NEGATION_WORDS = {
    "english": [
        "no", "not", "never", "without",
        "don't", "dont", "doesn't", "doesnt",
        "didn't", "didnt", "cannot", "can't",
        "cant", "haven't", "hasn't",
        "do not", "does not", "did not",
        "have not", "has not"
    ],

    "tamil": [
        "இல்லை", "இல்ல", "வரவில்லை", "இருக்கவில்லை"
    ],

    "hindi": [
        "नहीं", "नही", "मत"
    ]
}


def normalize_entity_text(text: str) -> str:
    """Normalize Unicode without removing regional language characters."""

    text = unicodedata.normalize("NFKC", text)
    return re.sub(r"\s+", " ", text).strip().lower()


def detect_negation(
    text: str,
    start: int,
    end: int,
    language: str
) -> bool:
    """Detect basic negation near a medical entity."""

    before = text[max(0, start - 60):start].lower()
    after = text[end:end + 40].lower()

    if language == "english":
        pattern = (
            r"\b(?:no|not|never|without|don't|dont|"
            r"doesn't|doesnt|didn't|didnt|can't|cant|"
            r"cannot|haven't|hasn't|do not|does not|"
            r"did not|have not|has not)"
            r"(?:\s+\w+){0,3}\s*$"
        )

        return bool(re.search(pattern, before))

    for word in NEGATION_WORDS.get(language, []):
        if word in before or word in after:
            return True

    return False


# ---------------------------------------------------------
# ENTITY EXTRACTION
# ---------------------------------------------------------

def extract_entities(text: str, language: str = "english") -> dict:
    """
    Extract symptoms, medical conditions, medications,
    duration and dosage from patient text.

    Entity status:
        reported = explicitly mentioned
        denied = detected within basic negation scope
    """

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Input text cannot be empty.")

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("Language must be english, tamil or hindi.")

    cleaned_text = normalize_entity_text(text)

    result = {
        "symptoms": [],
        "medical_conditions": [],
        "medications": [],
        "duration": None,
        "dosage": [],
    }

    # Extract medical entities
    for category, entities in MEDICAL_ENTITIES.items():

        for canonical_name, terms in entities.items():

            for term in terms:

                normalized_term = normalize_entity_text(term)

                if normalized_term.isascii():
                    pattern = (
                        r"(?<!\w)" +
                        re.escape(normalized_term) +
                        r"(?!\w)"
                    )
                else:
                    pattern = re.escape(normalized_term)

                for match in re.finditer(pattern, cleaned_text):

                    status = (
                        "denied"
                        if detect_negation(
                            cleaned_text,
                            match.start(),
                            match.end(),
                            language
                        )
                        else "reported"
                    )

                    item = {
                        "name": canonical_name,
                        "mention": match.group(),
                        "status": status
                    }

                    if item not in result[category]:
                        result[category].append(item)

    # Extract duration
    for pattern in DURATION_PATTERNS:

        match = re.search(
            pattern,
            cleaned_text,
            re.IGNORECASE
        )

        if match:
            result["duration"] = match.group()
            break

    # Extract dosage
    for pattern in DOSAGE_PATTERNS:

        for match in re.finditer(
            pattern,
            cleaned_text,
            re.IGNORECASE
        ):
            dosage = match.group()

            if dosage not in result["dosage"]:
                result["dosage"].append(dosage)

    return result
