"""Photo routes — upload, list, search, serve, delete."""

import os
from flask import Blueprint, request, jsonify, send_from_directory, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models.photo import Photo
from app.services.photo_service import (
    save_photo,
    get_user_photos,
    get_photo_path,
    delete_photo,
    get_folders,
)
from app.services.face_service import process_photo

photos_bp = Blueprint("photos", __name__)


@photos_bp.route("/upload", methods=["POST"])
@jwt_required()
def upload_photos():
    user_id = int(get_jwt_identity())

    if "photos" not in request.files:
        return jsonify({"error": "No photos provided"}), 400

    files = request.files.getlist("photos")
    if not files:
        return jsonify({"error": "No files selected"}), 400

    tags = request.form.get("tags", "")
    folder = request.form.get("folder", "Unsorted")

    results = []
    errors = []

    for file in files:
        if not file.filename:
            continue
        try:
            photo = save_photo(file, user_id, tags=tags, folder=folder)
            photo_path = get_photo_path(photo)

            # Process faces in background-safe manner
            try:
                faces = process_photo(photo_path, photo.id, user_id)
                photo_dict = photo.to_dict()
                photo_dict["faces_detected"] = len(faces)
                photo_dict["faces"] = [f.to_dict() for f in faces]
            except Exception as e:
                current_app.logger.warning(f"Face processing failed for {file.filename}: {e}")
                photo_dict = photo.to_dict()
                photo_dict["faces_detected"] = 0
                photo_dict["faces"] = []

            results.append(photo_dict)
        except ValueError as e:
            errors.append({"filename": file.filename, "error": str(e)})
        except Exception as e:
            errors.append({"filename": file.filename, "error": f"Upload failed: {str(e)}"})

    return jsonify({
        "message": f"Uploaded {len(results)} photo(s)",
        "photos": results,
        "errors": errors,
    }), 201 if results else 400


@photos_bp.route("", methods=["GET"])
@jwt_required()
def list_photos():
    user_id = int(get_jwt_identity())
    folder = request.args.get("folder")
    person_id = request.args.get("person_id", type=int)
    search = request.args.get("q")

    photos = get_user_photos(user_id, folder=folder, person_id=person_id, search_query=search)
    return jsonify({
        "photos": [p.to_dict() for p in photos],
        "count": len(photos),
    }), 200


@photos_bp.route("/<int:photo_id>", methods=["GET"])
@jwt_required()
def get_photo(photo_id):
    user_id = int(get_jwt_identity())
    photo = Photo.query.filter_by(id=photo_id, user_id=user_id).first_or_404()

    photo_dict = photo.to_dict()
    photo_dict["faces"] = [f.to_dict() for f in photo.faces.all()]
    return jsonify({"photo": photo_dict}), 200


@photos_bp.route("/<int:photo_id>", methods=["DELETE"])
@jwt_required()
def remove_photo(photo_id):
    user_id = int(get_jwt_identity())
    photo = Photo.query.filter_by(id=photo_id, user_id=user_id).first_or_404()
    delete_photo(photo)
    return jsonify({"message": "Photo deleted"}), 200


@photos_bp.route("/file/<filename>", methods=["GET"])
def serve_photo(filename):
    return send_from_directory(current_app.config["UPLOAD_FOLDER"], filename)


@photos_bp.route("/face/<filename>", methods=["GET"])
def serve_face(filename):
    return send_from_directory(current_app.config["FACES_FOLDER"], filename)


@photos_bp.route("/folders", methods=["GET"])
@jwt_required()
def list_folders():
    user_id = int(get_jwt_identity())
    folders = get_folders(user_id)
    return jsonify({"folders": folders}), 200


@photos_bp.route("/search", methods=["GET"])
@jwt_required()
def search_photos():
    user_id = int(get_jwt_identity())
    query = request.args.get("q", "")
    if not query:
        return jsonify({"error": "Search query is required"}), 400

    photos = get_user_photos(user_id, search_query=query)
    return jsonify({
        "photos": [p.to_dict() for p in photos],
        "count": len(photos),
        "query": query,
    }), 200
