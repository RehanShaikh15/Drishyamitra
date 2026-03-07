import { useState } from 'react';
import { peopleAPI, photosAPI } from '../services/api';

export default function BatchLabelModal({ clusters, people, onClose, onComplete }) {
    // One name per cluster: { [cluster_id]: "name" }
    const [labels, setLabels] = useState(
        () => clusters.reduce((acc, c) => ({ ...acc, [c.cluster_id]: '' }), {})
    );
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const filledCount = Object.values(labels).filter((v) => v.trim()).length;

    const handleNameChange = (clusterId, value) => {
        setLabels((prev) => ({ ...prev, [clusterId]: value }));
    };

    const handlePickPerson = (clusterId, personName) => {
        setLabels((prev) => ({ ...prev, [clusterId]: personName }));
    };

    const handleSaveAll = async () => {
        const toSend = clusters
            .filter((c) => labels[c.cluster_id]?.trim())
            .map((c) => {
                const name = labels[c.cluster_id].trim();
                const existing = people.find(
                    (p) => p.name.toLowerCase() === name.toLowerCase()
                );
                return existing
                    ? { face_ids: c.face_ids, person_id: existing.id }
                    : { face_ids: c.face_ids, person_name: name };
            });

        if (toSend.length === 0) return;

        setLoading(true);
        setError('');
        try {
            await peopleAPI.labelClusters({ clusters: toSend });
            onComplete();
        } catch (err) {
            setError(err.response?.data?.error || 'Failed to label clusters');
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="modal-overlay" onClick={onClose}>
            <div
                className="modal glass-card batch-modal"
                onClick={(e) => e.stopPropagation()}
            >
                <div className="modal-header">
                    <h2 className="modal-title">👥 Label Face Clusters</h2>
                    <button className="modal-close" onClick={onClose}>✕</button>
                </div>

                <p className="batch-subtitle">
                    {clusters.length} cluster{clusters.length !== 1 ? 's' : ''} detected
                    from {clusters.reduce((s, c) => s + c.size, 0)} unlabeled faces.
                    Name each group — faces of the same person are grouped together.
                </p>

                {error && (
                    <div className="auth-error" style={{ marginBottom: 'var(--space-md)' }}>
                        {error}
                    </div>
                )}

                <div className="batch-grid cluster-grid">
                    {clusters.map((cluster) => (
                        <div key={cluster.cluster_id} className="batch-face-card glass-card cluster-card">
                            <div className="cluster-faces-strip">
                                {cluster.faces.slice(0, 5).map((face, i) => (
                                    face.face_crop_path && (
                                        <img
                                            key={face.id}
                                            src={photosAPI.getFaceUrl(face.face_crop_path)}
                                            alt="Face"
                                            className="cluster-face-thumb"
                                            style={{ zIndex: 5 - i }}
                                        />
                                    )
                                ))}
                                {cluster.size > 5 && (
                                    <span className="cluster-more-badge">+{cluster.size - 5}</span>
                                )}
                            </div>
                            <span className="cluster-size-label">
                                {cluster.size} face{cluster.size !== 1 ? 's' : ''}
                            </span>
                            <input
                                type="text"
                                className="input batch-face-input"
                                placeholder="Enter name…"
                                value={labels[cluster.cluster_id] || ''}
                                onChange={(e) => handleNameChange(cluster.cluster_id, e.target.value)}
                                disabled={loading}
                            />
                            {people.length > 0 && (
                                <div className="batch-chips">
                                    {people.map((p) => (
                                        <button
                                            key={p.id}
                                            className={`person-chip${labels[cluster.cluster_id]?.toLowerCase() === p.name.toLowerCase() ? ' active' : ''}`}
                                            onClick={() => handlePickPerson(cluster.cluster_id, p.name)}
                                            disabled={loading}
                                            type="button"
                                        >
                                            {p.name}
                                        </button>
                                    ))}
                                </div>
                            )}
                        </div>
                    ))}
                </div>

                <div className="batch-footer">
                    <span className="batch-counter">
                        {filledCount} / {clusters.length} clusters named
                    </span>
                    <div className="batch-actions">
                        <button
                            className="btn btn-secondary btn-sm"
                            onClick={onClose}
                            disabled={loading}
                            type="button"
                        >
                            Cancel
                        </button>
                        <button
                            id="batch-save-all"
                            className="btn btn-primary"
                            onClick={handleSaveAll}
                            disabled={loading || filledCount === 0}
                            type="button"
                        >
                            {loading ? 'Saving…' : `Save All (${filledCount})`}
                        </button>
                    </div>
                </div>
            </div>
        </div>
    );
}
