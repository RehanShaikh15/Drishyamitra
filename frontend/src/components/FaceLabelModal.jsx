import { useState } from 'react';
import { peopleAPI, photosAPI } from '../services/api';

export default function FaceLabelModal({ face, people, onClose, onComplete }) {
    const [personName, setPersonName] = useState('');
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleLabelExisting = async (personId) => {
        setLoading(true);
        setError('');
        try {
            await peopleAPI.labelFace({ face_id: face.id, person_id: personId });
            onComplete();
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to label face');
        } finally {
            setLoading(false);
        }
    };

    const handleLabelNew = async (e) => {
        e.preventDefault();
        if (!personName.trim()) return;

        setLoading(true);
        setError('');
        try {
            await peopleAPI.labelFace({ face_id: face.id, person_name: personName.trim() });
            onComplete();
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to label face');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div className="modal glass-card" onClick={(e) => e.stopPropagation()}>
                <div className="modal-header">
                    <h2 className="modal-title">👤 Who is this?</h2>
                    <button className="modal-close" onClick={onClose}>✕</button>
                </div>

                {face.face_crop_path && (
                    <img
                        src={photosAPI.getFaceUrl(face.face_crop_path)}
                        alt="Detected face"
                        className="face-preview"
                    />
                )}

                {error && <div className="auth-error" style={{ marginBottom: 'var(--space-md)' }}>{error}</div>}

                {people.length > 0 && (
                    <>
                        <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: 'var(--space-sm)' }}>
                            Select an existing person:
                        </p>
                        <div className="existing-people">
                            {people.map((p) => (
                                <button
                                    key={p.id}
                                    className="person-chip"
                                    onClick={() => handleLabelExisting(p.id)}
                                    disabled={loading}
                                >
                                    {p.name}
                                </button>
                            ))}
                        </div>
                    </>
                )}

                <p style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', marginBottom: 'var(--space-sm)' }}>
                    Or enter a new name:
                </p>
                <form onSubmit={handleLabelNew} style={{ display: 'flex', gap: 'var(--space-sm)' }}>
                    <input
                        id="face-label-input"
                        type="text"
                        className="input"
                        placeholder="Enter person's name"
                        value={personName}
                        onChange={(e) => setPersonName(e.target.value)}
                        disabled={loading}
                        autoFocus
                    />
                    <button
                        id="face-label-submit"
                        type="submit"
                        className="btn btn-primary"
                        disabled={loading || !personName.trim()}
                    >
                        {loading ? '...' : 'Label'}
                    </button>
                </form>
            </div>
        </div>
    );
}
