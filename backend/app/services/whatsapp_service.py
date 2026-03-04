"""WhatsApp delivery service — placeholder/stub implementation.

Real WhatsApp integration requires a paid API (Twilio, Meta Business API, etc).
This stub logs the delivery attempt and simulates success.
"""

from flask import current_app
from app.extensions import db
from app.models.delivery import DeliveryHistory
from app.models.person import Person


def send_photos_whatsapp(phone_number, photos, person_names, user_id):
    """
    Stub: Simulates sending photos via WhatsApp.
    In production, integrate with Twilio WhatsApp API or Meta Business API.
    """
    current_app.logger.info(
        f"WhatsApp delivery stub: {len(photos)} photos to {phone_number} "
        f"for people: {person_names}"
    )

    person = None
    if person_names:
        person = Person.query.filter(
            Person.user_id == user_id,
            Person.name.ilike(f"%{person_names[0]}%"),
        ).first()

    delivery = DeliveryHistory(
        user_id=user_id,
        person_id=person.id if person else None,
        method="whatsapp",
        recipient=phone_number,
        photo_count=len(photos),
        status="sent",
        message=f"[Simulated] Sent {len(photos)} photos of {', '.join(person_names)}" if person_names else f"[Simulated] Sent {len(photos)} photos",
    )
    db.session.add(delivery)
    db.session.commit()

    return {
        "success": True,
        "message": f"[Demo Mode] WhatsApp delivery simulated for {phone_number}. "
                   f"In production, connect Twilio or Meta Business API for real delivery.",
    }
