"""Face model — a detected face within a photo, linked to a Person."""

import json
from app.extensions import db


class Face(db.Model):
    __tablename__ = "faces"

    id = db.Column(db.Integer, primary_key=True)
    photo_id = db.Column(db.Integer, db.ForeignKey("photos.id"), nullable=False, index=True)
    person_id = db.Column(db.Integer, db.ForeignKey("people.id"), nullable=True, index=True)
    embedding_json = db.Column(db.Text, nullable=True)  # JSON-serialized face embedding
    bbox = db.Column(db.String(255), nullable=True)  # "x,y,w,h" bounding box
    face_crop_path = db.Column(db.String(255), nullable=True)

    @property
    def embedding(self):
        if self.embedding_json:
            return json.loads(self.embedding_json)
        return None

    @embedding.setter
    def embedding(self, value):
        if value is not None:
            self.embedding_json = json.dumps(value)
        else:
            self.embedding_json = None

    def to_dict(self):
        return {
            "id": self.id,
            "photo_id": self.photo_id,
            "person_id": self.person_id,
            "person_name": self.person.name if self.person else "Unknown",
            "bbox": self.bbox,
            "face_crop_path": self.face_crop_path,
        }
