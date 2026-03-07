"""People routes — manage recognized persons and face labeling."""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.extensions import db
from app.models.person import Person
from app.models.face import Face
from app.models.photo import Photo
from app.services.face_service import cluster_faces

people_bp = Blueprint("people", __name__)


@people_bp.route("", methods=["GET"])
@jwt_required()
def list_people():
    user_id = int(get_jwt_identity())
    people = Person.query.filter_by(user_id=user_id).all()
    return jsonify({
        "people": [p.to_dict() for p in people],
        "count": len(people),
    }), 200


@people_bp.route("", methods=["POST"])
@jwt_required()
def create_person():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    name = data.get("name", "").strip()

    if not name:
        return jsonify({"error": "Name is required"}), 400

    person = Person(user_id=user_id, name=name)
    db.session.add(person)
    db.session.commit()

    return jsonify({"person": person.to_dict(), "message": f"Created person '{name}'"}), 201


@people_bp.route("/<int:person_id>", methods=["PUT"])
@jwt_required()
def update_person(person_id):
    user_id = int(get_jwt_identity())
    person = Person.query.filter_by(id=person_id, user_id=user_id).first_or_404()

    data = request.get_json()
    name = data.get("name", "").strip()
    if name:
        person.name = name
        db.session.commit()

    return jsonify({"person": person.to_dict(), "message": f"Updated to '{person.name}'"}), 200


@people_bp.route("/<int:person_id>", methods=["DELETE"])
@jwt_required()
def delete_person(person_id):
    user_id = int(get_jwt_identity())
    person = Person.query.filter_by(id=person_id, user_id=user_id).first_or_404()

    # Unlink faces (don't delete the faces, just remove person association)
    Face.query.filter_by(person_id=person.id).update({"person_id": None})
    db.session.delete(person)
    db.session.commit()

    return jsonify({"message": f"Deleted person '{person.name}'"}), 200


@people_bp.route("/<int:person_id>/photos", methods=["GET"])
@jwt_required()
def get_person_photos(person_id):
    user_id = int(get_jwt_identity())
    person = Person.query.filter_by(id=person_id, user_id=user_id).first_or_404()

    photos = Photo.query.join(Face).filter(
        Face.person_id == person.id,
        Photo.user_id == user_id,
    ).order_by(Photo.upload_date.desc()).all()

    return jsonify({
        "person": person.to_dict(),
        "photos": [p.to_dict() for p in photos],
        "count": len(photos),
    }), 200


@people_bp.route("/label", methods=["POST"])
@jwt_required()
def label_face():
    """Label an unknown face with a person name. Creates person if needed."""
    user_id = int(get_jwt_identity())
    data = request.get_json()

    face_id = data.get("face_id")
    person_name = data.get("person_name", "").strip()
    person_id = data.get("person_id")  # Optional: assign to existing person

    if not face_id:
        return jsonify({"error": "face_id is required"}), 400

    face = Face.query.get_or_404(face_id)

    # Verify the face belongs to a photo owned by this user
    photo = Photo.query.filter_by(id=face.photo_id, user_id=user_id).first()
    if not photo:
        return jsonify({"error": "Face not found in your photos"}), 404

    if person_id:
        person = Person.query.filter_by(id=person_id, user_id=user_id).first()
        if not person:
            return jsonify({"error": "Person not found"}), 404
    elif person_name:
        # Find or create person
        person = Person.query.filter(
            Person.user_id == user_id,
            Person.name.ilike(person_name),
        ).first()
        if not person:
            person = Person(user_id=user_id, name=person_name)
            db.session.add(person)
            db.session.flush()
    else:
        return jsonify({"error": "person_name or person_id is required"}), 400

    face.person_id = person.id
    db.session.commit()

    return jsonify({
        "message": f"Face labeled as '{person.name}'",
        "face": face.to_dict(),
        "person": person.to_dict(),
    }), 200


@people_bp.route("/label-batch", methods=["POST"])
@jwt_required()
def label_batch():
    """Label multiple faces at once."""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    labels = data.get("labels", [])

    if not labels or not isinstance(labels, list):
        return jsonify({"error": "labels array is required"}), 400

    results = []
    for entry in labels:
        face_id = entry.get("face_id")
        person_name = entry.get("person_name", "").strip()
        person_id = entry.get("person_id")

        if not face_id:
            continue

        face = Face.query.get(face_id)
        if not face:
            continue

        # Verify the face belongs to a photo owned by this user
        photo = Photo.query.filter_by(id=face.photo_id, user_id=user_id).first()
        if not photo:
            continue

        person = None
        if person_id:
            person = Person.query.filter_by(id=person_id, user_id=user_id).first()
        elif person_name:
            # Find or create person
            person = Person.query.filter(
                Person.user_id == user_id,
                Person.name.ilike(person_name),
            ).first()
            if not person:
                person = Person(user_id=user_id, name=person_name)
                db.session.add(person)
                db.session.flush()

        if person:
            face.person_id = person.id
            results.append({"face_id": face.id, "person_name": person.name})

    db.session.commit()

    return jsonify({
        "message": f"Labeled {len(results)} face(s)",
        "labeled": results,
        "count": len(results),
    }), 200


@people_bp.route("/unlabeled", methods=["GET"])
@jwt_required()
def get_unlabeled_faces():
    """Get all faces that haven't been labeled with a person."""
    user_id = int(get_jwt_identity())

    unlabeled = Face.query.join(Photo).filter(
        Photo.user_id == user_id,
        Face.person_id.is_(None),
    ).all()

    return jsonify({
        "faces": [f.to_dict() for f in unlabeled],
        "count": len(unlabeled),
    }), 200


@people_bp.route("/clusters", methods=["GET"])
@jwt_required()
def get_face_clusters():
    """Cluster unlabeled faces by embedding similarity."""
    user_id = int(get_jwt_identity())

    unlabeled = Face.query.join(Photo).filter(
        Photo.user_id == user_id,
        Face.person_id.is_(None),
        Face.embedding_json.isnot(None),
    ).all()

    # Build (face_id, embedding) pairs
    faces_with_emb = []
    face_lookup = {}
    for f in unlabeled:
        emb = f.embedding
        if emb is not None:
            faces_with_emb.append((f.id, emb))
            face_lookup[f.id] = f

    # Also include unlabeled faces without embeddings (they become single-face clusters)
    no_emb_faces = [f for f in unlabeled if f.embedding is None]

    # Run clustering
    clusters_raw = cluster_faces(faces_with_emb)

    # Add no-embedding faces as individual clusters
    for f in no_emb_faces:
        clusters_raw.append([f.id])
        face_lookup[f.id] = f

    clusters = []
    for idx, face_ids in enumerate(clusters_raw):
        cluster_faces_list = []
        for fid in face_ids:
            face = face_lookup.get(fid)
            if face:
                cluster_faces_list.append(face.to_dict())
        clusters.append({
            "cluster_id": idx,
            "face_ids": face_ids,
            "faces": cluster_faces_list,
            "size": len(face_ids),
        })

    return jsonify({
        "clusters": clusters,
        "cluster_count": len(clusters),
        "total_faces": len(unlabeled),
    }), 200


@people_bp.route("/label-cluster", methods=["POST"])
@jwt_required()
def label_cluster():
    """Label entire clusters of faces at once."""
    user_id = int(get_jwt_identity())
    data = request.get_json()
    cluster_labels = data.get("clusters", [])

    if not cluster_labels or not isinstance(cluster_labels, list):
        return jsonify({"error": "clusters array is required"}), 400

    results = []
    for entry in cluster_labels:
        face_ids = entry.get("face_ids", [])
        person_name = entry.get("person_name", "").strip()
        person_id = entry.get("person_id")

        if not face_ids or (not person_name and not person_id):
            continue

        # Resolve or create the person
        person = None
        if person_id:
            person = Person.query.filter_by(id=person_id, user_id=user_id).first()
        elif person_name:
            person = Person.query.filter(
                Person.user_id == user_id,
                Person.name.ilike(person_name),
            ).first()
            if not person:
                person = Person(user_id=user_id, name=person_name)
                db.session.add(person)
                db.session.flush()

        if not person:
            continue

        # Assign person to all faces in the cluster
        labeled_count = 0
        for fid in face_ids:
            face = Face.query.get(fid)
            if not face:
                continue
            photo = Photo.query.filter_by(id=face.photo_id, user_id=user_id).first()
            if not photo:
                continue
            face.person_id = person.id
            labeled_count += 1

        results.append({
            "person_name": person.name,
            "labeled_count": labeled_count,
        })

    db.session.commit()

    total = sum(r["labeled_count"] for r in results)
    return jsonify({
        "message": f"Labeled {total} face(s) across {len(results)} cluster(s)",
        "results": results,
        "total_labeled": total,
    }), 200
