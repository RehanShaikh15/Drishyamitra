"""Photo management service — upload, organize, search."""

import os
import uuid
from PIL import Image
from flask import current_app
from app.extensions import db
from app.models.photo import Photo


ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "bmp", "webp", "tiff"}


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def save_photo(file, user_id, tags="", folder="Unsorted"):
    """Save an uploaded photo file and create a DB record."""
    if not allowed_file(file.filename):
        raise ValueError(f"File type not allowed. Supported: {ALLOWED_EXTENSIONS}")

    # Generate unique filename
    ext = file.filename.rsplit(".", 1)[1].lower()
    unique_name = f"{uuid.uuid4().hex}.{ext}"
    upload_path = os.path.join(current_app.config["UPLOAD_FOLDER"], unique_name)

    # Save file
    file.save(upload_path)

    # Create thumbnail (optional resize for very large files)
    try:
        img = Image.open(upload_path)
        if max(img.size) > 4000:
            img.thumbnail((4000, 4000), Image.LANCZOS)
            img.save(upload_path, quality=90)
    except Exception:
        pass  # Keep original if resize fails

    # Create DB record
    photo = Photo(
        user_id=user_id,
        filename=unique_name,
        original_name=file.filename,
        tags=tags,
        folder=folder,
    )
    db.session.add(photo)
    db.session.commit()

    return photo


def get_user_photos(user_id, folder=None, person_id=None, search_query=None):
    """Get photos for a user with optional filters."""
    from app.models.face import Face

    query = Photo.query.filter_by(user_id=user_id)

    if folder and folder != "All":
        query = query.filter_by(folder=folder)

    if person_id:
        query = query.join(Face).filter(Face.person_id == person_id)

    if search_query:
        search_term = f"%{search_query}%"
        query = query.filter(
            db.or_(
                Photo.original_name.ilike(search_term),
                Photo.tags.ilike(search_term),
                Photo.folder.ilike(search_term),
            )
        )

    return query.order_by(Photo.upload_date.desc()).all()


def get_photo_path(photo):
    """Get the full filesystem path for a photo."""
    return os.path.join(current_app.config["UPLOAD_FOLDER"], photo.filename)


def delete_photo(photo):
    """Delete a photo file and its DB record."""
    photo_path = get_photo_path(photo)
    if os.path.exists(photo_path):
        os.remove(photo_path)

    # Delete face crops
    for face in photo.faces.all():
        if face.face_crop_path:
            crop_path = os.path.join(current_app.config["FACES_FOLDER"], face.face_crop_path)
            if os.path.exists(crop_path):
                os.remove(crop_path)

    db.session.delete(photo)
    db.session.commit()


def get_folders(user_id):
    """Get all unique folders for a user."""
    folders = db.session.query(Photo.folder).filter_by(user_id=user_id).distinct().all()
    return sorted(set(f[0] for f in folders if f[0]))
