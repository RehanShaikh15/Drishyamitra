import { useState } from 'react';
import { photosAPI } from '../services/api';
import PhotoLightbox from './PhotoLightbox';

export default function PhotoGallery({ photos, onDelete, onLabelFace }) {
    const [lightboxIndex, setLightboxIndex] = useState(null);

    if (!photos || photos.length === 0) {
        return (
            <div className="empty-state">
                <div className="empty-icon">📷</div>
                <h3 className="empty-title">No photos yet</h3>
                <p className="empty-text">Upload some photos to get started with AI-powered organization!</p>
            </div>
        );
    }

    return (
        <>
            <div className="photo-grid" id="photo-grid">
                {photos.map((photo, index) => (
                    <div
                        key={photo.id}
                        className="photo-card"
                        style={{ animationDelay: `${index * 0.05}s` }}
                        onClick={() => setLightboxIndex(index)}
                    >
                        <img
                            src={photosAPI.getPhotoUrl(photo.filename)}
                            alt={photo.original_name}
                            loading="lazy"
                        />

                        <div className="photo-card-overlay">
                            <button
                                className="overlay-btn"
                                title="Delete photo"
                                onClick={(e) => {
                                    e.stopPropagation();
                                    if (confirm('Delete this photo?')) onDelete?.(photo.id);
                                }}
                            >
                                🗑
                            </button>
                        </div>

                        <div className="photo-card-info">
                            <div className="photo-card-name" title={photo.original_name}>
                                {photo.original_name}
                            </div>
                            <div className="photo-card-faces">
                                {photo.face_count > 0 && (
                                    <span className="badge badge-primary">
                                        👤 {photo.face_count} face{photo.face_count !== 1 ? 's' : ''}
                                    </span>
                                )}
                                {photo.folder && photo.folder !== 'Unsorted' && (
                                    <span className="badge badge-success">📁 {photo.folder}</span>
                                )}
                            </div>
                        </div>
                    </div>
                ))}
            </div>

            {lightboxIndex !== null && (
                <PhotoLightbox
                    photos={photos}
                    initialIndex={lightboxIndex}
                    onClose={() => setLightboxIndex(null)}
                />
            )}
        </>
    );
}
