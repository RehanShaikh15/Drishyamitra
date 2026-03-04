"""Photo model for uploaded images."""

from datetime import datetime, timezone
from app.extensions import db


class Photo(db.Model):
    __tablename__ = "photos"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)
    original_name = db.Column(db.String(255), nullable=False)
    upload_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    tags = db.Column(db.Text, default="")  # Comma-separated tags
    folder = db.Column(db.String(255), default="Unsorted")

    # Relationships
    faces = db.relationship("Face", backref="photo", lazy="dynamic", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "filename": self.filename,
            "original_name": self.original_name,
            "upload_date": self.upload_date.isoformat() if self.upload_date else None,
            "tags": self.tags,
            "folder": self.folder,
            "face_count": self.faces.count(),
        }
