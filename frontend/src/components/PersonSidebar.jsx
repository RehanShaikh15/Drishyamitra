export default function PersonSidebar({ people, selectedPerson, onSelectPerson, unlabeledCount, onShowUnlabeled }) {
    return (
        <aside className="sidebar" id="person-sidebar">
            <div className="sidebar-section">
                <div className="sidebar-title">People</div>

                <div
                    className={`person-item ${!selectedPerson ? 'active' : ''}`}
                    onClick={() => onSelectPerson(null)}
                >
                    <div className="person-avatar-sm">🌐</div>
                    <span>All Photos</span>
                </div>

                {people.map((person) => (
                    <div
                        key={person.id}
                        className={`person-item ${selectedPerson === person.id ? 'active' : ''}`}
                        onClick={() => onSelectPerson(person.id)}
                    >
                        <div className="person-avatar-sm">
                            {person.name.charAt(0).toUpperCase()}
                        </div>
                        <span>{person.name}</span>
                        <span className="person-count">{person.photo_count}</span>
                    </div>
                ))}

                {people.length === 0 && (
                    <p style={{ fontSize: '0.8rem', color: 'var(--text-muted)', padding: '0.5rem 0.75rem' }}>
                        No people recognized yet. Upload photos to start!
                    </p>
                )}
            </div>

            {unlabeledCount > 0 && (
                <div className="sidebar-section">
                    <div className="sidebar-title">Needs Labeling</div>
                    <div
                        className="person-item"
                        onClick={onShowUnlabeled}
                        style={{ cursor: 'pointer' }}
                    >
                        <div className="person-avatar-sm" style={{ background: 'rgba(255, 184, 0, 0.2)', color: 'var(--accent-warning)' }}>
                            ?
                        </div>
                        <span>Unknown Faces</span>
                        <span className="badge badge-warning">{unlabeledCount}</span>
                    </div>
                </div>
            )}

            <div className="sidebar-section" style={{ marginTop: 'auto' }}>
                <div className="sidebar-title">Quick Stats</div>
                <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', padding: '0 0.75rem' }}>
                    <div>👤 {people.length} people</div>
                    <div>❓ {unlabeledCount} unlabeled</div>
                </div>
            </div>
        </aside>
    );
}
