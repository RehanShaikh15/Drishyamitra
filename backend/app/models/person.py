"""Person model — a labeled individual recognized across photos."""

from datetime import datetime, timezone
from app.extensions import db


class Person(db.Model):
    __tablename__ = "people"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    name = db.Column(db.String(120), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    faces = db.relationship("Face", backref="person", lazy="dynamic", cascade="all, delete-orphan")
    deliveries = db.relationship("DeliveryHistory", backref="person", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "photo_count": self.faces.count(),
        }
