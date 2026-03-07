"""Face detection and recognition service using DeepFace."""

import os
import json
import uuid
import numpy as np
from PIL import Image
from flask import current_app
from app.extensions import db
from app.models.face import Face
from app.models.person import Person

# DeepFace is imported lazily to avoid slow startup
_deepface = None


def _get_deepface():
    global _deepface
    if _deepface is None:
        from deepface import DeepFace
        _deepface = DeepFace
    return _deepface


def detect_faces(image_path):
    """
    Detect faces in an image and return their bounding boxes.
    Returns a list of dicts: [{"bbox": [x, y, w, h], "confidence": float}]
    """
    DeepFace = _get_deepface()
    try:
        results = DeepFace.extract_faces(
            img_path=image_path,
            detector_backend="retinaface",
            enforce_detection=False,
            align=True,
        )
        faces = []
        for r in results:
            if r.get("confidence", 0) > 0.5:
                area = r.get("facial_area", {})
                faces.append({
                    "bbox": [area.get("x", 0), area.get("y", 0),
                             area.get("w", 0), area.get("h", 0)],
                    "confidence": r.get("confidence", 0),
                    "face": r.get("face"),  # numpy array of the face crop
                })
        return faces
    except Exception as e:
        current_app.logger.warning(f"Face detection failed for {image_path}: {e}")
        return []


def get_embedding(image_path):
    """Generate a Facenet512 embedding for a face image."""
    DeepFace = _get_deepface()
    try:
        result = DeepFace.represent(
            img_path=image_path,
            model_name="Facenet512",
            detector_backend="skip",  # Already cropped
            enforce_detection=False,
        )
        if result and len(result) > 0:
            return result[0].get("embedding", None)
    except Exception as e:
        current_app.logger.warning(f"Embedding generation failed: {e}")
    return None


def cosine_similarity(a, b):
    """Compute cosine similarity between two embedding vectors."""
    a = np.array(a)
    b = np.array(b)
    norm_a = np.linalg.norm(a)
    norm_b = np.linalg.norm(b)
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return float(np.dot(a, b) / (norm_a * norm_b))


def recognize_face(embedding, user_id, threshold=0.68):
    """
    Compare a face embedding against all known faces for this user.
    Returns the matched Person object or None.
    """
    known_faces = Face.query.join(Person).filter(
        Person.user_id == user_id,
        Face.person_id.isnot(None),
        Face.embedding_json.isnot(None),
    ).all()

    best_match = None
    best_score = 0.0

    for face in known_faces:
        known_emb = face.embedding
        if known_emb is None:
            continue
        score = cosine_similarity(embedding, known_emb)
        if score > threshold and score > best_score:
            best_score = score
            best_match = face.person

    return best_match


def cluster_faces(faces_with_embeddings, threshold=0.68):
    """
    Cluster faces by embedding similarity using union-find.

    Args:
        faces_with_embeddings: list of (face_id, embedding_vector) tuples
        threshold: cosine similarity threshold for same-person

    Returns:
        list of clusters, each cluster is a list of face_ids
    """
    n = len(faces_with_embeddings)
    if n == 0:
        return []

    # Union-Find helpers
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    # Compare all pairs and merge if similar enough
    embeddings = [np.array(e) for _, e in faces_with_embeddings]
    for i in range(n):
        for j in range(i + 1, n):
            score = cosine_similarity(embeddings[i], embeddings[j])
            if score >= threshold:
                union(i, j)

    # Group by root
    from collections import defaultdict
    groups = defaultdict(list)
    for idx in range(n):
        root = find(idx)
        groups[root].append(faces_with_embeddings[idx][0])  # face_id

    return list(groups.values())


def save_face_crop(image_path, bbox, faces_folder):
    """Crop the face from the original image and save it."""
    try:
        img = Image.open(image_path)
        x, y, w, h = bbox
        # Add some padding
        pad = int(max(w, h) * 0.15)
        left = max(0, x - pad)
        top = max(0, y - pad)
        right = min(img.width, x + w + pad)
        bottom = min(img.height, y + h + pad)

        face_crop = img.crop((left, top, right, bottom))
        crop_filename = f"face_{uuid.uuid4().hex[:12]}.jpg"
        crop_path = os.path.join(faces_folder, crop_filename)
        face_crop.save(crop_path, "JPEG", quality=90)
        return crop_filename
    except Exception as e:
        current_app.logger.warning(f"Face crop save failed: {e}")
        return None


def process_photo(photo_path, photo_id, user_id):
    """
    Full pipeline: detect faces → crop → embed → recognize → save to DB.
    Returns list of Face objects created.
    """
    faces_folder = current_app.config["FACES_FOLDER"]
    detected = detect_faces(photo_path)
    face_records = []

    for det in detected:
        bbox = det["bbox"]

        # Save face crop
        crop_filename = save_face_crop(photo_path, bbox, faces_folder)
        if not crop_filename:
            continue

        crop_path = os.path.join(faces_folder, crop_filename)

        # Generate embedding
        embedding = get_embedding(crop_path)

        # Try to recognize
        matched_person = None
        if embedding:
            matched_person = recognize_face(embedding, user_id)

        # Create Face record
        face = Face(
            photo_id=photo_id,
            person_id=matched_person.id if matched_person else None,
            bbox=f"{bbox[0]},{bbox[1]},{bbox[2]},{bbox[3]}",
            face_crop_path=crop_filename,
        )
        if embedding:
            face.embedding = embedding

        db.session.add(face)
        face_records.append(face)

    db.session.commit()
    return face_records
