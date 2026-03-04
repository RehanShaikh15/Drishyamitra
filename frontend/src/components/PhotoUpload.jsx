import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { photosAPI } from '../services/api';

export default function PhotoUpload({ onComplete }) {
    const [uploading, setUploading] = useState(false);
    const [progress, setProgress] = useState(0);
    const [tags, setTags] = useState('');
    const [folder, setFolder] = useState('Unsorted');
    const [results, setResults] = useState(null);

    const onDrop = useCallback(async (acceptedFiles) => {
        if (acceptedFiles.length === 0) return;

        setUploading(true);
        setProgress(0);
        setResults(null);

        const formData = new FormData();
        acceptedFiles.forEach((file) => formData.append('photos', file));
        formData.append('tags', tags);
        formData.append('folder', folder);

        try {
            const res = await photosAPI.upload(formData);
            setResults(res.data);
            setProgress(100);
            setTimeout(() => {
                onComplete?.();
            }, 1500);
        } catch (err) {
            setResults({
                message: 'Upload failed',
                errors: [{ filename: 'Upload', error: err.response?.data?.error || err.message }],
                photos: [],
            });
        } finally {
            setUploading(false);
        }
    }, [tags, folder, onComplete]);

    const { getRootProps, getInputProps, isDragActive } = useDropzone({
        onDrop,
        accept: { 'image/*': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'] },
        disabled: uploading,
    });

    return (
        <div style={{ marginBottom: 'var(--space-xl)' }}>
            <div style={{ display: 'flex', gap: 'var(--space-md)', marginBottom: 'var(--space-md)' }}>
                <input
                    id="upload-tags"
                    type="text"
                    className="input"
                    placeholder="Tags (comma separated)"
                    value={tags}
                    onChange={(e) => setTags(e.target.value)}
                    style={{ flex: 1 }}
                />
                <input
                    id="upload-folder"
                    type="text"
                    className="input"
                    placeholder="Folder name"
                    value={folder}
                    onChange={(e) => setFolder(e.target.value)}
                    style={{ width: '200px' }}
                />
            </div>

            <div
                {...getRootProps()}
                className={`upload-zone ${isDragActive ? 'drag-active' : ''}`}
                id="upload-dropzone"
            >
                <input {...getInputProps()} />
                <div className="upload-icon">📁</div>
                {uploading ? (
                    <>
                        <p className="upload-text">Processing photos & detecting faces...</p>
                        <div className="upload-progress">
                            <div className="progress-bar">
                                <div className="progress-bar-fill" style={{ width: `${progress}%` }} />
                            </div>
                        </div>
                    </>
                ) : isDragActive ? (
                    <p className="upload-text">Drop your photos here!</p>
                ) : (
                    <>
                        <p className="upload-text">Drag & drop photos here</p>
                        <p className="upload-hint">or click to browse • JPG, PNG, WebP supported</p>
                    </>
                )}
            </div>

            {results && (
                <div className="glass-card" style={{ padding: 'var(--space-md)', marginTop: 'var(--space-md)' }}>
                    <p style={{ fontWeight: 600, marginBottom: 'var(--space-sm)' }}>
                        ✅ {results.message}
                    </p>
                    {results.photos?.map((p, i) => (
                        <div key={i} style={{ fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                            📷 {p.original_name} — {p.faces_detected || 0} face(s) detected
                        </div>
                    ))}
                    {results.errors?.map((e, i) => (
                        <div key={i} style={{ fontSize: '0.85rem', color: 'var(--accent-error)' }}>
                            ⚠️ {e.filename}: {e.error}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
