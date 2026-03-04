"""DeliveryHistory model — tracks photo deliveries via email/WhatsApp."""

from datetime import datetime, timezone
from app.extensions import db


class DeliveryHistory(db.Model):
    __tablename__ = "delivery_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    person_id = db.Column(db.Integer, db.ForeignKey("people.id"), nullable=True)
    method = db.Column(db.String(20), nullable=False)  # "email" or "whatsapp"
    recipient = db.Column(db.String(255), nullable=False)
    photo_count = db.Column(db.Integer, default=0)
    status = db.Column(db.String(20), default="pending")  # pending, sent, failed
    message = db.Column(db.Text, default="")
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "person_id": self.person_id,
            "person_name": self.person.name if self.person else "N/A",
            "method": self.method,
            "recipient": self.recipient,
            "photo_count": self.photo_count,
            "status": self.status,
            "message": self.message,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }
