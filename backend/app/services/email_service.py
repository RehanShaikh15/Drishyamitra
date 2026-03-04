"""Email delivery service using Gmail SMTP."""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from flask import current_app
from app.extensions import db
from app.models.delivery import DeliveryHistory
from app.models.person import Person


def send_photos_email(recipient_email, photos, person_names, user_id):
    """
    Send photos to a recipient via Gmail SMTP.
    
    Args:
        recipient_email: Email address to send to
        photos: List of Photo model objects
        person_names: List of person names for context
        user_id: Current user's ID
    
    Returns:
        dict with success status and message
    """
    gmail_address = current_app.config["GMAIL_ADDRESS"]
    gmail_password = current_app.config["GMAIL_APP_PASSWORD"]

    if not gmail_address or not gmail_password:
        return {
            "success": False,
            "message": "Gmail credentials not configured. Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env",
        }

    # Build email
    msg = MIMEMultipart()
    msg["From"] = gmail_address
    msg["To"] = recipient_email
    msg["Subject"] = f"Drishyamitra - Photos of {', '.join(person_names)}" if person_names else "Drishyamitra - Your Photos"

    body = f"""
    <html>
    <body style="font-family: Arial, sans-serif; color: #333;">
        <h2 style="color: #6C63FF;">📸 Drishyamitra Photo Delivery</h2>
        <p>Here are the photos you requested{f' of <strong>{", ".join(person_names)}</strong>' if person_names else ''}.</p>
        <p>{len(photos)} photo(s) attached.</p>
        <hr>
        <p style="color: #888; font-size: 12px;">Sent via Drishyamitra AI Photo Management System</p>
    </body>
    </html>
    """
    msg.attach(MIMEText(body, "html"))

    # Attach photos (limit to 10 to avoid size issues)
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    attached_count = 0
    for photo in photos[:10]:
        photo_path = os.path.join(upload_folder, photo.filename)
        if os.path.exists(photo_path):
            try:
                with open(photo_path, "rb") as f:
                    img_data = f.read()
                img_attachment = MIMEImage(img_data, name=photo.original_name)
                msg.attach(img_attachment)
                attached_count += 1
            except Exception as e:
                current_app.logger.warning(f"Failed to attach {photo.filename}: {e}")

    if attached_count == 0:
        return {"success": False, "message": "No photo files found to attach."}

    # Send email
    try:
        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(gmail_address, gmail_password)
            server.send_message(msg)

        # Log delivery
        person = None
        if person_names:
            person = Person.query.filter(
                Person.user_id == user_id,
                Person.name.ilike(f"%{person_names[0]}%"),
            ).first()

        delivery = DeliveryHistory(
            user_id=user_id,
            person_id=person.id if person else None,
            method="email",
            recipient=recipient_email,
            photo_count=attached_count,
            status="sent",
            message=f"Sent {attached_count} photos of {', '.join(person_names)}" if person_names else f"Sent {attached_count} photos",
        )
        db.session.add(delivery)
        db.session.commit()

        return {
            "success": True,
            "message": f"Successfully sent {attached_count} photo(s) to {recipient_email}",
        }

    except smtplib.SMTPAuthenticationError:
        return {
            "success": False,
            "message": "Gmail authentication failed. Check your App Password in .env",
        }
    except Exception as e:
        current_app.logger.error(f"Email send failed: {e}")

        delivery = DeliveryHistory(
            user_id=user_id,
            method="email",
            recipient=recipient_email,
            photo_count=0,
            status="failed",
            message=str(e),
        )
        db.session.add(delivery)
        db.session.commit()

        return {"success": False, "message": f"Failed to send email: {str(e)}"}
