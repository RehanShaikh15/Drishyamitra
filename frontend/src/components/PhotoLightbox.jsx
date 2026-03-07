import { useState, useEffect, useCallback } from 'react';
import { photosAPI } from '../services/api';

export default function PhotoLightbox({ photos, initialIndex = 0, onClose }) {
    const [currentIndex, setCurrentIndex] = useState(initialIndex);
    const photo = photos[currentIndex];

    const goPrev = useCallback(() => {
        setCurrentIndex((i) => (i > 0 ? i - 1 : photos.length - 1));
    }, [photos.length]);

    const goNext = useCallback(() => {
        setCurrentIndex((i) => (i < photos.length - 1 ? i + 1 : 0));
    }, [photos.length]);

    useEffect(() => {
        const handleKey = (e) => {
            if (e.key === 'Escape') onClose();
            else if (e.key === 'ArrowLeft') goPrev();
            else if (e.key === 'ArrowRight') goNext();
        };
        window.addEventListener('keydown', handleKey);
        return () => window.removeEventListener('keydown', handleKey);
    }, [onClose, goPrev, goNext]);

    if (!photo) return null;

    const formattedDate = photo.upload_date
        ? new Date(photo.upload_date).toLocaleDateString('en-IN', {
            day: 'numeric', month: 'short', year: 'numeric',
            hour: '2-digit', minute: '2-digit',
        })
        : '';

    return (
        <div className="lightbox-overlay" onClick={onClose}>
            <div className="lightbox-content" onClick={(e) => e.stopPropagation()}>
                <button className="lightbox-close" onClick={onClose}>✕</button>

                {photos.length > 1 && (
                    <>
                        <button
                            className="lightbox-nav lightbox-prev"
                            onClick={goPrev}
                            aria-label="Previous photo"
                        >
                            ‹
                        </button>
                        <button
                            className="lightbox-nav lightbox-next"
                            onClick={goNext}
                            aria-label="Next photo"
                        >
                            ›
                        </button>
                    </>
                )}

                <img
                    src={photosAPI.getPhotoUrl(photo.filename)}
                    alt={photo.original_name}
                    className="lightbox-image"
                />

                <div className="lightbox-info">
                    <div className="lightbox-name">{photo.original_name}</div>
                    <div className="lightbox-meta">
                        {formattedDate && <span>📅 {formattedDate}</span>}
                        {photo.face_count > 0 && (
                            <span>👤 {photo.face_count} face{photo.face_count !== 1 ? 's' : ''}</span>
                        )}
                        {photo.folder && photo.folder !== 'Unsorted' && (
                            <span>📁 {photo.folder}</span>
                        )}
                        {photos.length > 1 && (
                            <span className="lightbox-counter">
                                {currentIndex + 1} / {photos.length}
                            </span>
                        )}
                    </div>
                </div>
            </div>
        </div>
    );
}
