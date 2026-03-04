"""Chat service — NLP chatbot powered by Groq API."""

import json
from flask import current_app
from app.extensions import db
from app.models.person import Person
from app.models.photo import Photo
from app.models.face import Face
from app.services.email_service import send_photos_email
from app.services.whatsapp_service import send_photos_whatsapp

_groq_client = None


def _get_groq_client():
    global _groq_client
    if _groq_client is None:
        from groq import Groq
        api_key = current_app.config["GROQ_API_KEY"]
        if not api_key:
            raise ValueError("GROQ_API_KEY is not configured. Please set it in your .env file.")
        _groq_client = Groq(api_key=api_key)
    return _groq_client


SYSTEM_PROMPT = """You are Drishyamitra, an AI photo management assistant. You help users find, organize, and share their photos.

When the user makes a request, analyze it and respond with a JSON object containing:
{
  "intent": "show_photos" | "send_email" | "send_whatsapp" | "list_people" | "organize" | "info" | "greeting" | "general",
  "person_names": ["list of person names mentioned"],
  "folder": "folder name if mentioned",
  "search_query": "search terms if any",
  "recipient_email": "email if mentioned for sending",
  "recipient_phone": "phone number if mentioned",
  "date_filter": "date description if mentioned",
  "message": "A friendly response message to show the user",
  "action_summary": "Brief description of what action to take"
}

Rules:
- Always return valid JSON only, nothing else.
- For greetings, set intent to "greeting" and provide a warm response.
- If the user asks to see/show/find photos, use "show_photos" intent.
- If the user asks to send/email photos, use "send_email" intent.
- If the user asks to send via WhatsApp, use "send_whatsapp" intent.
- If the user asks about people/who is recognized, use "list_people" intent.
- Extract person names carefully from the query.
- For general questions about the system, use "info" intent.
- Be warm, friendly, and helpful in your messages.
"""


def process_chat_message(user_message, user_id):
    """
    Process a chat message using Groq API and execute the parsed intent.
    Returns a response dict with message, data, and action results.
    """
    try:
        client = _get_groq_client()

        # Get AI response
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_message},
            ],
            temperature=0.3,
            max_tokens=500,
        )

        response_text = completion.choices[0].message.content.strip()

        # Parse JSON response
        try:
            # Handle potential markdown code blocks
            if response_text.startswith("```"):
                response_text = response_text.split("```")[1]
                if response_text.startswith("json"):
                    response_text = response_text[4:]
            parsed = json.loads(response_text)
        except json.JSONDecodeError:
            return {
                "message": "I understood your request but had trouble processing it. Could you rephrase?",
                "intent": "error",
                "data": None,
            }

        intent = parsed.get("intent", "general")
        person_names = parsed.get("person_names", [])
        ai_message = parsed.get("message", "I'm here to help!")

        # Execute intent
        result = execute_intent(intent, person_names, parsed, user_id)

        return {
            "message": ai_message,
            "intent": intent,
            "data": result.get("data"),
            "action_result": result.get("action_result"),
        }

    except ValueError as e:
        return {"message": str(e), "intent": "error", "data": None}
    except Exception as e:
        current_app.logger.error(f"Chat processing error: {e}")
        return {
            "message": "I'm having trouble connecting to my AI brain right now. Please try again later.",
            "intent": "error",
            "data": None,
        }


def execute_intent(intent, person_names, parsed, user_id):
    """Execute the parsed intent and return results."""
    if intent == "show_photos":
        return _handle_show_photos(person_names, parsed, user_id)
    elif intent == "send_email":
        return _handle_send_email(person_names, parsed, user_id)
    elif intent == "send_whatsapp":
        return _handle_send_whatsapp(person_names, parsed, user_id)
    elif intent == "list_people":
        return _handle_list_people(user_id)
    elif intent in ("greeting", "info", "general"):
        return {"data": None, "action_result": None}
    else:
        return {"data": None, "action_result": None}


def _handle_show_photos(person_names, parsed, user_id):
    """Find photos matching the person names and search query."""
    photos = []

    if person_names:
        for name in person_names:
            person = Person.query.filter(
                Person.user_id == user_id,
                Person.name.ilike(f"%{name}%"),
            ).first()
            if person:
                person_photos = Photo.query.join(Face).filter(
                    Face.person_id == person.id,
                    Photo.user_id == user_id,
                ).all()
                photos.extend(person_photos)

    search_query = parsed.get("search_query")
    if not photos and search_query:
        search_term = f"%{search_query}%"
        photos = Photo.query.filter(
            Photo.user_id == user_id,
            db.or_(
                Photo.tags.ilike(search_term),
                Photo.original_name.ilike(search_term),
                Photo.folder.ilike(search_term),
            )
        ).all()

    # Deduplicate
    seen = set()
    unique_photos = []
    for p in photos:
        if p.id not in seen:
            seen.add(p.id)
            unique_photos.append(p.to_dict())

    return {"data": {"photos": unique_photos, "count": len(unique_photos)}, "action_result": None}


def _handle_send_email(person_names, parsed, user_id):
    """Send photos of specified people via email."""
    recipient = parsed.get("recipient_email", "")
    if not recipient:
        return {
            "data": None,
            "action_result": {"success": False, "message": "No recipient email address provided."},
        }

    # Gather photos
    photos_result = _handle_show_photos(person_names, parsed, user_id)
    photos_data = photos_result.get("data", {})
    photo_count = photos_data.get("count", 0) if photos_data else 0

    if photo_count == 0:
        return {
            "data": photos_data,
            "action_result": {"success": False, "message": "No photos found to send."},
        }

    # Get actual photo paths
    photo_ids = [p["id"] for p in photos_data["photos"]]
    photos = Photo.query.filter(Photo.id.in_(photo_ids)).all()

    result = send_photos_email(recipient, photos, person_names, user_id)
    return {"data": photos_data, "action_result": result}


def _handle_send_whatsapp(person_names, parsed, user_id):
    """Send photos via WhatsApp."""
    phone = parsed.get("recipient_phone", "")
    if not phone:
        return {
            "data": None,
            "action_result": {"success": False, "message": "No phone number provided."},
        }

    photos_result = _handle_show_photos(person_names, parsed, user_id)
    photos_data = photos_result.get("data", {})
    photo_count = photos_data.get("count", 0) if photos_data else 0

    if photo_count == 0:
        return {
            "data": photos_data,
            "action_result": {"success": False, "message": "No photos found to send."},
        }

    photo_ids = [p["id"] for p in photos_data["photos"]]
    photos = Photo.query.filter(Photo.id.in_(photo_ids)).all()

    result = send_photos_whatsapp(phone, photos, person_names, user_id)
    return {"data": photos_data, "action_result": result}


def _handle_list_people(user_id):
    """List all recognized people."""
    people = Person.query.filter_by(user_id=user_id).all()
    return {
        "data": {"people": [p.to_dict() for p in people]},
        "action_result": None,
    }
