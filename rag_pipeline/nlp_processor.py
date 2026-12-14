
import re
import unicodedata


SUPPORTED_LANGUAGES = {
    "english": "English",
    "tamil": "Tamil",
    "hindi": "Hindi",
}


def normalize_text(text: str) -> str:
    """Normalize Unicode and whitespace without removing language characters."""

    if not isinstance(text, str):
        raise TypeError("Input must be a string.")

    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def detect_language(text: str, fallback: str = "english") -> str:
    """Detect Tamil and Hindi using Unicode script ranges."""

    if not isinstance(text, str) or not text.strip():
        return fallback

    tamil_count = 0
    hindi_count = 0

    for char in text:
        code = ord(char)

        if 0x0B80 <= code <= 0x0BFF:
            tamil_count += 1
        elif 0x0900 <= code <= 0x097F:
            hindi_count += 1

    if tamil_count > hindi_count and tamil_count > 0:
        return "tamil"

    if hindi_count > tamil_count and hindi_count > 0:
        return "hindi"

    return fallback


# ---------------------------------------------------------
# MEDICAL INTENT KEYWORDS
# ---------------------------------------------------------

INTENT_KEYWORDS = {

    "emergency": [
        # English
        "emergency", "chest pain", "difficulty breathing",
        "can't breathe", "cannot breathe", "unable to breathe",
        "not breathing", "unconscious", "severe bleeding",
        "heavy bleeding", "stroke", "heart attack",
        "seizure", "suicidal thoughts",

        # Tamil
        "நெஞ்சு வலி", "மார்பு வலி", "மூச்சுத்திணறல்",
        "மூச்சு விட முடியவில்லை", "சுயநினைவற்ற",
        "அதிக இரத்தப்போக்கு", "பக்கவாதம்",

        # Hindi
        "सीने में दर्द", "छाती में दर्द",
        "साँस लेने में कठिनाई", "सांस लेने में कठिनाई",
        "साँस नहीं आ रही", "बेहोश",
        "भारी रक्तस्राव", "लकवा",
    ],

    "report_explanation": [
        # English
        "medical report", "blood report", "blood test",
        "test result", "test results", "lab report",
        "scan report", "x-ray report", "mri report",
        "ct scan report", "my report", "explain my report",
        "hemoglobin", "hba1c", "creatinine",

        # Tamil
        "மருத்துவ அறிக்கை", "இரத்த அறிக்கை",
        "இரத்த பரிசோதனை", "பரிசோதனை முடிவு",
        "எனது அறிக்கை", "ஸ்கேன் அறிக்கை",

        # Hindi
        "मेडिकल रिपोर्ट", "खून की जाँच",
        "रक्त जाँच", "जाँच का परिणाम",
        "मेरी रिपोर्ट", "स्कैन रिपोर्ट",
    ],

    "medication_information": [
        # English
        "medicine", "medication", "tablet", "dosage",
        "dose", "side effect", "side effects", "drug",
        "antibiotic", "prescription", "medicine usage",
        "how to take", "metformin", "paracetamol",
        "insulin", "medication information",

        # Tamil
        "மருந்து", "மாத்திரை", "மருந்தின் அளவு",
        "பக்கவிளைவு", "மருந்துச் சீட்டு",
        "மெட்ஃபோர்மின்", "பாராசிட்டமால்",

        # Hindi
        "दवा", "गोली", "खुराक", "दुष्प्रभाव",
        "साइड इफेक्ट", "प्रिस्क्रिप्शन",
        "मेटफॉर्मिन", "पैरासिटामोल",
    ],

    "symptom_guidance": [
        # English
        "symptom", "symptoms", "pain", "fever", "headache",
        "cough", "vomiting", "dizziness", "swelling",
        "nausea", "fatigue", "weakness", "rash",
        "stomach ache", "back pain", "sore throat",
        "my head hurts", "feeling sick",

        # Tamil
        "அறிகுறி", "வலி", "காய்ச்சல்", "தலைவலி",
        "இருமல்", "வாந்தி", "தலைச்சுற்றல்",
        "வீக்கம்", "சோர்வு", "பலவீனம்",
        "வயிற்று வலி", "தொண்டை வலி",

        # Hindi
        "लक्षण", "दर्द", "बुखार", "सिरदर्द",
        "खाँसी", "खांसी", "उल्टी", "चक्कर",
        "सूजन", "थकान", "कमजोरी", "पेट दर्द",
        "गले में दर्द",
    ],

    "prevention_and_wellness": [
        # English
        "prevent", "prevention", "healthy lifestyle",
        "healthy diet", "diet plan", "exercise",
        "avoid", "risk factor", "stay healthy",
        "nutrition", "fitness", "weight management",

        # Tamil
        "தடுப்பு", "ஆரோக்கியமான வாழ்க்கை",
        "உணவு முறை", "உடற்பயிற்சி",
        "ஆரோக்கியம்", "ஊட்டச்சத்து",

        # Hindi
        "बचाव", "रोकथाम", "स्वस्थ जीवनशैली",
        "स्वस्थ आहार", "व्यायाम", "पोषण",
        "स्वास्थ्य",
    ],

    "condition_explanation": [
        # English
        "what is", "what are", "explain",
        "meaning of", "what does it mean",
        "causes of", "information about",
        "tell me about", "define",
        "hypertension", "diabetes", "asthma",
        "arthritis", "pneumonia", "anemia",
        "kidney disease", "heart disease",

        # Tamil
        "என்றால் என்ன", "என்ன அர்த்தம்",
        "விளக்கவும்", "பற்றி சொல்லுங்கள்",
        "உயர் இரத்த அழுத்தம்", "நீரிழிவு",
        "ஆஸ்துமா", "நிமோனியா",

        # Hindi
        "क्या है", "क्या होता है",
        "समझाइए", "अर्थ क्या है",
        "के बारे में बताएं", "उच्च रक्तचाप",
        "मधुमेह", "दमा", "निमोनिया",
    ],
}


# ---------------------------------------------------------
# NEGATION DETECTION
# ---------------------------------------------------------

NEGATION_WORDS = {
    "english": [
        "no", "not", "never", "without",
        "don't", "dont", "doesn't", "doesnt",
        "didn't", "didnt", "cannot", "can't",
        "cant", "haven't", "hasn't",
    ],

    "tamil": [
        "இல்லை", "இல்ல", "வரவில்லை",
        "இருக்கவில்லை",
    ],

    "hindi": [
        "नहीं", "नही", "मत",
    ],
}


def is_negated(text: str, phrase: str, language: str = "english") -> bool:
    """Detect basic negation immediately before or after a medical phrase."""

    text = normalize_text(text).lower()
    phrase = phrase.lower()

    position = text.find(phrase)

    if position == -1:
        return False

    before = text[max(0, position - 60):position]
    after = text[position + len(phrase):position + len(phrase) + 40]

    if language == "english":

        # Explicit breathing emergency phrases must not be suppressed.
        if phrase in [
            "not breathing",
            "cannot breathe",
            "can't breathe",
            "unable to breathe",
        ]:
            return False

        words_before = before.split()
        nearby_before = words_before[-4:]

        if any(word in NEGATION_WORDS["english"] for word in nearby_before):
            return True

        # Examples: chest pain is absent / fever is not present.
        if re.search(
            r"\b(is|are|was|were)\s+(not|absent)\b",
            after
        ):
            return True

        return False

    if language in ("tamil", "hindi"):
        negations = NEGATION_WORDS[language]

        return any(
            word in before or word in after
            for word in negations
        )

    return False


def _contains_keyword(text: str, keywords: list, language: str) -> bool:
    """Match keywords and check their local negation context."""

    for keyword in keywords:

        if keyword.isascii():
            pattern = (
                r"(?<!\w)" +
                re.escape(keyword.lower()) +
                r"(?!\w)"
            )

            matches = list(
                re.finditer(pattern, text.lower())
            )

        else:
            matches = list(
                re.finditer(re.escape(keyword), text)
            )

        for match in matches:

            if not is_negated(text, keyword, language):
                return True

    return False


# ---------------------------------------------------------
# MEDICAL INTENT DETECTION
# ---------------------------------------------------------

def detect_medical_intent(text: str) -> str:
    """
    Identify likely medical intent.

    Priority:
    Emergency > Report > Medication > Symptom >
    Prevention > Condition > General.
    """

    query = normalize_text(text).lower()

    if not query:
        return "unknown"

    language = detect_language(query)

    # Emergency priority
    if _contains_keyword(
        query, INTENT_KEYWORDS["emergency"], language
    ):
        return "emergency"

    # Report explanation
    if _contains_keyword(
        query, INTENT_KEYWORDS["report_explanation"], language
    ):
        return "report_explanation"

    # Medication information
    if _contains_keyword(
        query, INTENT_KEYWORDS["medication_information"], language
    ):
        return "medication_information"

    # Symptom guidance
    if _contains_keyword(
        query, INTENT_KEYWORDS["symptom_guidance"], language
    ):
        return "symptom_guidance"

    # Prevention and wellness
    if _contains_keyword(
        query, INTENT_KEYWORDS["prevention_and_wellness"], language
    ):
        return "prevention_and_wellness"

    # Condition explanation
    if _contains_keyword(
        query, INTENT_KEYWORDS["condition_explanation"], language
    ):
        return "condition_explanation"

    return "general_medical_question"


# ---------------------------------------------------------
# MAIN NLP ENTRY POINT
# ---------------------------------------------------------

def process_query(text: str, selected_language: str = None) -> dict:
    """Main NLP entry point. Existing interface is preserved."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Query cannot be empty.")

    cleaned_text = normalize_text(text)

    if selected_language:
        language = selected_language.lower()

        if language not in SUPPORTED_LANGUAGES:
            raise ValueError(
                f"Unsupported language: {selected_language}"
            )
    else:
        language = detect_language(cleaned_text)

    intent = detect_medical_intent(cleaned_text)

    return {
        "original_query": text,
        "processed_query": cleaned_text,
        "language": language,
        "intent": intent,
    }
