
from rag_pipeline.nlp_processor import process_query
from rag_pipeline.entity_extractor import extract_entities
from rag_pipeline.followup_generator import (
    FOLLOW_UP_QUESTIONS,
    EMERGENCY_MESSAGES,
)

SUPPORTED_LANGUAGES = {"english", "tamil", "hindi"}


def _contains_any(text, words):
    text = text.lower()
    return any(word.lower() in text for word in words)


def _get_conversation_text(state):
    return " ".join(state["messages"])


def _detect_duration(text, entities):
    if entities.get("duration"):
        return True

    duration_words = [
        "today", "yesterday", "since", "for two days",
        "for three days", "hours", "days", "weeks", "months",
        "நேற்று", "இன்று", "நாட்களாக", "வாரங்களாக",
        "மாதங்களாக", "மணி நேரமாக",
        "कल", "आज", "दिनों से", "हफ्तों से", "महीनों से"
    ]

    return _contains_any(text, duration_words)


def _detect_severity(text):
    severity_words = [
        "mild", "moderate", "severe", "slight",
        "very painful", "extremely painful",
        "லேசான", "மிதமான", "கடுமையான",
        "हल्का", "मध्यम", "गंभीर"
    ]

    return _contains_any(text, severity_words)


def _detect_progression(text):
    progression_words = [
        "getting better", "improving", "getting worse",
        "worsening", "staying the same", "unchanged",
        "குறைகிறது", "அதிகரிக்கிறது", "மாறவில்லை",
        "बेहतर", "बढ़ रहा", "बढ़ रही", "वैसा ही"
    ]

    return _contains_any(text, progression_words)


def _ask_question(state, field):
    language = state["language"]

    state["pending_field"] = field
    state["asked_fields"].append(field)

    return {
        "status": "question",
        "should_ask": True,
        "language": language,
        "intent": state["intent"],
        "question_id": field,
        "question": FOLLOW_UP_QUESTIONS[language][field],
        "reason": f"Additional information is needed: {field}.",
    }


def _build_response(state):
    language = state["language"]
    intent = state["intent"]
    text = _get_conversation_text(state)

    entities = extract_entities(text, language=language)

    # Symptom-related interview
    if intent == "symptom_guidance":

        # Collect symptom duration
        if (
            "duration" not in state["answers"]
            and not _detect_duration(text, entities)
        ):
            return _ask_question(state, "duration")

        # Collect symptom severity
        if (
            "severity" not in state["answers"]
            and not _detect_severity(text)
        ):
            return _ask_question(state, "severity")

        # Ask about associated symptoms
        if "associated" not in state["answers"]:
            symptoms = entities.get("symptoms", [])

            if len(symptoms) <= 1:
                return _ask_question(state, "associated")

        # Ask about symptom progression
        if (
            "worsening" not in state["answers"]
            and not _detect_progression(text)
        ):
            return _ask_question(state, "worsening")

    # Medical report explanation
    elif intent == "report_explanation":
        if "report" not in state["answers"]:
            return _ask_question(state, "report")

    # Medication information
    elif intent == "medication_information":

        if not entities.get("medications") and (
            "medication_name" not in state["answers"]
        ):
            return _ask_question(state, "medication_name")

        if "medication_general" not in state["answers"]:
            return _ask_question(state, "medication_general")

    # Condition explanation
    elif intent == "condition_explanation":
        if "condition" not in state["answers"]:
            return _ask_question(state, "condition")

    # Other requests
    else:
        if "general" not in state["answers"]:
            return _ask_question(state, "general")

    state["pending_field"] = None
    state["complete"] = True

    return {
        "status": "ready_for_rag",
        "should_ask": False,
        "ready_for_rag": True,
        "language": language,
        "intent": intent,
        "message": "The initial information collection is complete. The query can now be passed to the RAG pipeline.",
        "rag_query": text,
        "entities": entities,
        "answers": state["answers"],
    }


def start_conversation(
    initial_message: str,
    selected_language: str | None = None,
) -> dict:

    if not isinstance(initial_message, str) or not initial_message.strip():
        raise ValueError("Initial message cannot be empty.")

    if (
        selected_language is not None
        and selected_language not in SUPPORTED_LANGUAGES
    ):
        raise ValueError("Unsupported language.")

    processed = process_query(
        initial_message,
        selected_language=selected_language,
    )

    language = processed["language"]
    intent = processed["intent"]

    state = {
        "language": language,
        "intent": intent,
        "messages": [initial_message.strip()],
        "asked_fields": [],
        "answers": {},
        "pending_field": None,
        "complete": False,
    }

    # Emergency check before asking routine questions
    if intent == "emergency":
        return {
            "state": state,
            "response": {
                "status": "emergency",
                "should_ask": False,
                "language": language,
                "intent": intent,
                "message": EMERGENCY_MESSAGES[language],
                "ready_for_rag": False,
            },
        }

    return {
        "state": state,
        "response": _build_response(state),
    }


def continue_conversation(state: dict, message: str) -> dict:

    if not isinstance(state, dict):
        raise TypeError("Conversation state must be a dictionary.")

    if not isinstance(message, str) or not message.strip():
        raise ValueError("Patient message cannot be empty.")

    if state.get("complete"):
        return {
            "state": state,
            "response": {
                "status": "already_complete",
                "should_ask": False,
                "ready_for_rag": True,
                "message": "Information collection is already complete.",
                "rag_query": _get_conversation_text(state),
            },
        }

    message = message.strip()
    state["messages"].append(message)

    language = state["language"]

    # Recheck every new message for emergency keywords
    latest = process_query(
        message,
        selected_language=language,
    )

    if latest["intent"] == "emergency":
        return {
            "state": state,
            "response": {
                "status": "emergency",
                "should_ask": False,
                "language": language,
                "intent": "emergency",
                "message": EMERGENCY_MESSAGES[language],
                "ready_for_rag": False,
            },
        }

    # Save the patient's answer to the previous question
    pending_field = state.get("pending_field")

    if pending_field:
        state["answers"][pending_field] = message
        state["pending_field"] = None

    return {
        "state": state,
        "response": _build_response(state),
    }
