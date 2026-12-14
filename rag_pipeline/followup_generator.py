
from rag_pipeline.nlp_processor import process_query
from rag_pipeline.entity_extractor import extract_entities


SUPPORTED_LANGUAGES = {"english", "tamil", "hindi"}


FOLLOW_UP_QUESTIONS = {
    "english": {
        "duration": "When did the symptoms start, and how long have you been experiencing them?",
        "severity": "How severe are your symptoms: mild, moderate, or severe?",
        "associated": "Are you experiencing any other symptoms along with this?",
        "worsening": "Are your symptoms getting better, staying the same, or getting worse?",
        "report": "Which test result or medical term would you like me to explain? Share its value and reference range if available.",
        "medication_name": "What is the exact name of the medication you are asking about?",
        "medication_dose": "What dosage and schedule are written on your prescription or medication label?",
        "medication_general": "What would you like to know about this medication: its purpose, instructions, or possible side effects?",
        "condition": "Which aspect would you like explained: symptoms, causes, tests, or treatment options?",
        "general": "Could you provide a little more detail about what you would like help understanding?"
    },

    "tamil": {
        "duration": "இந்த அறிகுறிகள் எப்போது தொடங்கின? எவ்வளவு நாட்களாக இருக்கின்றன?",
        "severity": "உங்கள் அறிகுறிகள் எந்த அளவிற்கு உள்ளன: லேசானதா, மிதமானதா அல்லது கடுமையானதா?",
        "associated": "இதனுடன் வேறு ஏதேனும் அறிகுறிகள் உள்ளனவா?",
        "worsening": "உங்கள் அறிகுறிகள் குறைகின்றனவா, மாறாமல் உள்ளனவா அல்லது அதிகரிக்கின்றனவா?",
        "report": "எந்தப் பரிசோதனை முடிவை அல்லது மருத்துவச் சொல்லை விளக்க வேண்டும்? அதன் மதிப்பு மற்றும் குறிப்பிடப்பட்ட சாதாரண வரம்பு இருந்தால் பகிரவும்.",
        "medication_name": "நீங்கள் கேட்கும் மருந்தின் சரியான பெயர் என்ன?",
        "medication_dose": "மருந்துச் சீட்டில் அல்லது மருந்து லேபிளில் குறிப்பிடப்பட்டுள்ள அளவு மற்றும் எடுத்துக்கொள்ளும் முறையைப் பகிர முடியுமா?",
        "medication_general": "இந்த மருந்தைப் பற்றி எதைத் தெரிந்துகொள்ள விரும்புகிறீர்கள்: அதன் பயன்பாடு, எடுத்துக்கொள்ளும் முறை அல்லது பக்கவிளைவுகள்?",
        "condition": "எதைப் பற்றி விளக்கம் வேண்டும்: அறிகுறிகள், காரணங்கள், பரிசோதனைகள் அல்லது சிகிச்சை முறைகள்?",
        "general": "நீங்கள் தெரிந்துகொள்ள விரும்புவதைப் பற்றி இன்னும் கொஞ்சம் விவரமாகச் சொல்ல முடியுமா?"
    },

    "hindi": {
        "duration": "ये लक्षण कब शुरू हुए और कितने समय से हैं?",
        "severity": "आपके लक्षण कितने गंभीर हैं: हल्के, मध्यम या गंभीर?",
        "associated": "क्या इसके साथ आपको कोई अन्य लक्षण भी हैं?",
        "worsening": "क्या आपके लक्षण बेहतर हो रहे हैं, वैसे ही हैं या बढ़ रहे हैं?",
        "report": "आप किस जाँच के परिणाम या मेडिकल शब्द को समझना चाहते हैं? यदि उपलब्ध हो, तो उसका मान और सामान्य संदर्भ सीमा भी बताएं।",
        "medication_name": "आप जिस दवा के बारे में पूछ रहे हैं, उसका सही नाम क्या है?",
        "medication_dose": "आपके प्रिस्क्रिप्शन या दवा के लेबल पर कौन-सी खुराक और समय लिखा है?",
        "medication_general": "आप इस दवा के बारे में क्या जानना चाहते हैं: इसका उपयोग, लेने का तरीका या संभावित दुष्प्रभाव?",
        "condition": "आप किस बारे में जानना चाहते हैं: लक्षण, कारण, जाँच या उपचार के विकल्प?",
        "general": "आप क्या समझना चाहते हैं, इसके बारे में थोड़ा और बता सकते हैं?"
    }
}


EMERGENCY_MESSAGES = {
    "english": (
        "Your message mentions a potentially serious symptom. "
        "If you are experiencing severe chest pain, difficulty breathing, "
        "or another medical emergency, contact local emergency services "
        "or go to the nearest emergency department now. "
        "Do not wait for this assistant."
    ),
    "tamil": (
        "உங்கள் செய்தியில் அவசர மருத்துவ கவனம் தேவைப்படக்கூடிய அறிகுறி "
        "குறிப்பிடப்பட்டுள்ளது. கடுமையான நெஞ்சுவலி, மூச்சுத்திணறல் அல்லது "
        "வேறு அவசர நிலை இருந்தால் உடனடியாக உள்ளூர் அவசர உதவியை அழைக்கவும் "
        "அல்லது அருகிலுள்ள அவசர சிகிச்சைப் பிரிவுக்குச் செல்லவும். "
        "இந்த உதவியாளரின் பதிலுக்காகக் காத்திருக்க வேண்டாம்."
    ),
    "hindi": (
        "आपके संदेश में एक संभावित गंभीर लक्षण का उल्लेख है। "
        "यदि आपको सीने में तेज दर्द, साँस लेने में कठिनाई या कोई अन्य "
        "चिकित्सीय आपात स्थिति है, तो तुरंत स्थानीय आपातकालीन सेवा से "
        "संपर्क करें या नज़दीकी आपातकालीन विभाग जाएँ। "
        "इस सहायक के उत्तर का इंतज़ार न करें।"
    )
}


def generate_follow_up(
    question: str,
    conversation_history: list[str] | None = None,
    selected_language: str | None = None
) -> dict:
    """
    Generate one relevant follow-up question based on
    medical intent, extracted entities and conversation history.

    This module supports clarification, not diagnosis.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("Question cannot be empty.")

    if conversation_history is None:
        conversation_history = []

    if not isinstance(conversation_history, list):
        raise TypeError("conversation_history must be a list of strings.")

    if not all(isinstance(item, str) for item in conversation_history):
        raise TypeError("Every conversation history item must be a string.")

    if selected_language is not None and selected_language not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported language.")

    processed = process_query(
        question,
        selected_language=selected_language
    )

    language = processed["language"]
    intent = processed["intent"]

    if language not in SUPPORTED_LANGUAGES:
        language = "english"

    entities = extract_entities(question, language=language)

    history_text = " ".join(
        conversation_history + [question]
    ).lower()

    questions = FOLLOW_UP_QUESTIONS[language]

    def response(key, reason):
        return {
            "should_ask": True,
            "language": language,
            "intent": intent,
            "question": questions[key],
            "reason": reason,
            "entities": entities
        }

    # Emergency messages take priority over routine questioning.
    if intent == "emergency":
        return {
            "should_ask": False,
            "language": language,
            "intent": intent,
            "question": None,
            "message": EMERGENCY_MESSAGES[language],
            "reason": "Potential emergency detected. Routine questioning stopped.",
            "entities": entities
        }

    # Symptom-related interview
    if intent == "symptom_guidance":

        duration_known = (
            entities.get("duration") is not None
            or any(word in history_text for word in [
                "yesterday", "today", "days", "weeks",
                "months", "hours", "since", "நாட்களாக",
                "மணி நேரம்", "நேற்று", "இன்று",
                "दिन", "हफ्ते", "महीने", "घंटे", "कल"
            ])
        )

        if not duration_known:
            return response("duration", "Symptom duration is missing.")

        severity_known = any(word in history_text for word in [
            "mild", "moderate", "severe",
            "slight", "very painful",
            "லேசான", "மிதமான", "கடுமையான",
            "हल्का", "मध्यम", "गंभीर"
        ])

        if not severity_known:
            return response("severity", "Symptom severity is missing.")

        associated_symptoms_known = any(
            len(entities.get(category, [])) > 1
            for category in ["symptoms"]
        )

        if not associated_symptoms_known:
            return response(
                "associated",
                "Additional symptoms need clarification."
            )

        return response(
            "worsening",
            "Symptom progression needs clarification."
        )

    # Medical report clarification
    if intent == "report_explanation":
        return response(
            "report",
            "Specific report findings need clarification."
        )

    # Medication clarification
    if intent == "medication_information":

        if not entities.get("medications"):
            return response(
                "medication_name",
                "The medication name is missing."
            )

        dose_known = any(
            number in history_text
            for number in ["mg", "mcg", "ml", "milligram"]
        )

        if not dose_known:
            return response(
                "medication_dose",
                "Medication dosage information is missing."
            )

        return response(
            "medication_general",
            "The user's medication information needs clarification."
        )

    # General condition explanation
    if intent == "condition_explanation":
        return response(
            "condition",
            "The specific information required needs clarification."
        )

    # Prevention and general questions
    return response(
        "general",
        "More information is needed to understand the user's request."
    )
