import { useState, useEffect, useCallback } from 'react';
import PhotoUpload from '../components/PhotoUpload';
import PhotoGallery from '../components/PhotoGallery';
import PersonSidebar from '../components/PersonSidebar';
import FaceLabelModal from '../components/FaceLabelModal';
import BatchLabelModal from '../components/BatchLabelModal';
import DeliveryHistory from '../components/DeliveryHistory';
import { photosAPI, peopleAPI } from '../services/api';

export default function DashboardPage() {
    const [photos, setPhotos] = useState([]);
    const [people, setPeople] = useState([]);
    const [unlabeledFaces, setUnlabeledFaces] = useState([]);
    const [clusters, setClusters] = useState([]);
    const [selectedPerson, setSelectedPerson] = useState(null);
    const [searchQuery, setSearchQuery] = useState('');
    const [loading, setLoading] = useState(true);
    const [showUpload, setShowUpload] = useState(false);
    const [showLabelModal, setShowLabelModal] = useState(false);
    const [showDelivery, setShowDelivery] = useState(false);
    const [currentFace, setCurrentFace] = useState(null);
    const [showBatchModal, setShowBatchModal] = useState(false);
    const [clusterLoading, setClusterLoading] = useState(false);

    const loadPhotos = useCallback(async () => {
        try {
            const params = {};
            if (selectedPerson) params.person_id = selectedPerson;
            if (searchQuery) params.q = searchQuery;
            const res = await photosAPI.list(params);
            setPhotos(res.data.photos);
        } catch (err) {
            console.error('Failed to load photos:', err);
        }
    }, [selectedPerson, searchQuery]);

    const loadPeople = async () => {
        try {
            const res = await peopleAPI.list();
            setPeople(res.data.people);
        } catch (err) {
            console.error('Failed to load people:', err);
        }
    };

    const loadUnlabeled = async () => {
        try {
            const res = await peopleAPI.getUnlabeled();
            setUnlabeledFaces(res.data.faces);
        } catch (err) {
            console.error('Failed to load unlabeled faces:', err);
        }
    };

    const loadClusters = async () => {
        setClusterLoading(true);
        try {
            const res = await peopleAPI.getClusters();
            setClusters(res.data.clusters);
        } catch (err) {
            console.error('Failed to load clusters:', err);
        } finally {
            setClusterLoading(false);
        }
    };

    useEffect(() => {
        const init = async () => {
            setLoading(true);
            await Promise.all([loadPhotos(), loadPeople(), loadUnlabeled()]);
            setLoading(false);
        };
        init();
    }, [loadPhotos]);

    const handleUploadComplete = () => {
        loadPhotos();
        loadPeople();
        loadUnlabeled();
        setShowUpload(false);
    };

    const handleDeletePhoto = async (photoId) => {
        try {
            await photosAPI.delete(photoId);
            setPhotos(prev => prev.filter(p => p.id !== photoId));
            loadPeople();
        } catch (err) {
            console.error('Delete failed:', err);
        }
    };

    const handleLabelFace = (face) => {
        setCurrentFace(face);
        setShowLabelModal(true);
    };

    const handleLabelComplete = () => {
        setShowLabelModal(false);
        setCurrentFace(null);
        loadPeople();
        loadUnlabeled();
        loadPhotos();
    };

    const handleShowClusters = async () => {
        if (unlabeledFaces.length > 0) {
            await loadClusters();
            setShowBatchModal(true);
        }
    };

    const handleSearch = (e) => {
        e.preventDefault();
        loadPhotos();
    };

    return (
        <div className="dashboard">
            <PersonSidebar
                people={people}
                selectedPerson={selectedPerson}
                onSelectPerson={(id) => {
                    setSelectedPerson(id === selectedPerson ? null : id);
                }}
                unlabeledCount={unlabeledFaces.length}
                onShowUnlabeled={handleShowClusters}
            />

            <div className="main-content">
                <div className="content-header">
                    <h1 className="content-title">
                        {selectedPerson
                            ? `📸 ${people.find(p => p.id === selectedPerson)?.name || 'Photos'}`
                            : '📸 All Photos'}
                    </h1>
                    <div className="content-actions">
                        <form onSubmit={handleSearch} style={{ display: 'flex', gap: '0.5rem' }}>
                            <input
                                id="search-photos"
                                type="text"
                                className="input"
                                placeholder="Search photos..."
                                value={searchQuery}
                                onChange={(e) => setSearchQuery(e.target.value)}
                                style={{ width: '200px' }}
                            />
                        </form>
                        <button
                            id="toggle-upload"
                            className="btn btn-primary btn-sm"
                            onClick={() => setShowUpload(!showUpload)}
                        >
                            {showUpload ? '✕ Close' : '📤 Upload'}
                        </button>
                        <button
                            id="toggle-delivery"
                            className="btn btn-secondary btn-sm"
                            onClick={() => setShowDelivery(!showDelivery)}
                        >
                            📬 History
                        </button>
                    </div>
                </div>

                {showUpload && (
                    <PhotoUpload onComplete={handleUploadComplete} />
                )}

                {showDelivery && (
                    <DeliveryHistory />
                )}

                {loading ? (
                    <div className="empty-state">
                        <div className="loading-spinner" />
                        <p>Loading your photos...</p>
                    </div>
                ) : (
                    <PhotoGallery
                        photos={photos}
                        onDelete={handleDeletePhoto}
                        onLabelFace={handleLabelFace}
                    />
                )}
            </div>

            {showLabelModal && currentFace && (
                <FaceLabelModal
                    face={currentFace}
                    people={people}
                    onClose={() => { setShowLabelModal(false); setCurrentFace(null); }}
                    onComplete={handleLabelComplete}
                />
            )}

            {showBatchModal && clusters.length > 0 && (
                <BatchLabelModal
                    clusters={clusters}
                    people={people}
                    onClose={() => setShowBatchModal(false)}
                    onComplete={() => {
                        setShowBatchModal(false);
                        loadPeople();
                        loadUnlabeled();
                        loadPhotos();
                    }}
                />
            )}

            {clusterLoading && (
                <div className="modal-overlay">
                    <div className="empty-state" style={{ color: 'white' }}>
                        <div className="loading-spinner" />
                        <p>Clustering faces…</p>
                    </div>
                </div>
            )}
        </div>
    );
}
