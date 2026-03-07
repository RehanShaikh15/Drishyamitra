import { useState, useRef, useEffect } from 'react';
import { chatAPI, photosAPI } from '../services/api';
import PhotoLightbox from '../components/PhotoLightbox';

export default function ChatPage() {
    const [messages, setMessages] = useState([
        {
            role: 'assistant',
            content: "👋 Hi! I'm **Drishyamitra**, your AI photo assistant. Ask me to find photos, send them via email, or organize your collection. Try saying:\n\n• \"Show me photos of Mom\"\n• \"Send John's pictures to john@email.com\"\n• \"Who is recognized in my photos?\"",
            data: null,
        },
    ]);
    const [input, setInput] = useState('');
    const [loading, setLoading] = useState(false);
    const [lightbox, setLightbox] = useState(null); // { photos, index }
    const messagesEndRef = useRef(null);
    const inputRef = useRef(null);

    useEffect(() => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
    }, [messages]);

    const handleSend = async (e) => {
        e.preventDefault();
        const text = input.trim();
        if (!text || loading) return;

        setInput('');
        setMessages(prev => [...prev, { role: 'user', content: text }]);
        setLoading(true);

        try {
            const res = await chatAPI.send(text);
            const { response, intent, data, action_result } = res.data;

            setMessages(prev => [
                ...prev,
                {
                    role: 'assistant',
                    content: response,
                    intent,
                    data,
                    action_result,
                },
            ]);
        } catch (err) {
            setMessages(prev => [
                ...prev,
                {
                    role: 'assistant',
                    content: '❌ Sorry, I encountered an error. Please try again.',
                    intent: 'error',
                },
            ]);
        } finally {
            setLoading(false);
            inputRef.current?.focus();
        }
    };

    const handlePhotoClick = (photos, index) => {
        setLightbox({ photos, index });
    };

    return (
        <div className="chat-page">
            <div className="chat-header">
                <h1 className="content-title">💬 Drishyamitra Chat</h1>
                <p style={{ color: 'var(--text-secondary)', fontSize: '0.9rem' }}>
                    Ask me anything about your photos — search, send, organize.
                </p>
            </div>

            <div className="chat-messages" id="chat-messages">
                {messages.map((msg, i) => (
                    <div key={i} className={`chat-bubble ${msg.role}`}>
                        <div dangerouslySetInnerHTML={{ __html: formatMessage(msg.content) }} />

                        {msg.data?.photos?.length > 0 && (
                            <div className="chat-photos">
                                {msg.data.photos.slice(0, 8).map((photo, idx) => (
                                    <img
                                        key={photo.id}
                                        src={photosAPI.getPhotoUrl(photo.filename)}
                                        alt={photo.original_name}
                                        className="chat-photo-thumb"
                                        onClick={() => handlePhotoClick(msg.data.photos, idx)}
                                    />
                                ))}
                                {msg.data.count > 8 && (
                                    <div style={{
                                        display: 'flex', alignItems: 'center', justifyContent: 'center',
                                        background: 'var(--bg-card-hover)', borderRadius: 'var(--radius-sm)',
                                        color: 'var(--text-muted)', fontSize: '0.8rem',
                                    }}>
                                        +{msg.data.count - 8} more
                                    </div>
                                )}
                            </div>
                        )}

                        {msg.data?.people && (
                            <div style={{ marginTop: '0.5rem', display: 'flex', flexWrap: 'wrap', gap: '0.25rem' }}>
                                {msg.data.people.map((p) => (
                                    <span key={p.id} className="badge badge-primary">
                                        {p.name} ({p.photo_count})
                                    </span>
                                ))}
                            </div>
                        )}

                        {msg.action_result && (
                            <div className={`chat-action-result ${msg.action_result.success ? 'success' : 'error'}`}>
                                {msg.action_result.success ? '✅' : '⚠️'} {msg.action_result.message}
                            </div>
                        )}
                    </div>
                ))}

                {loading && (
                    <div className="chat-typing">
                        <span /><span /><span />
                    </div>
                )}

                <div ref={messagesEndRef} />
            </div>

            <form className="chat-input-area" onSubmit={handleSend} id="chat-form">
                <input
                    ref={inputRef}
                    id="chat-input"
                    type="text"
                    className="input"
                    placeholder="Ask Drishyamitra... e.g. 'Show photos of Priya'"
                    value={input}
                    onChange={(e) => setInput(e.target.value)}
                    disabled={loading}
                />
                <button
                    id="chat-send"
                    type="submit"
                    className="btn btn-primary"
                    disabled={loading || !input.trim()}
                >
                    {loading ? '...' : '➤'}
                </button>
            </form>

            {lightbox && (
                <PhotoLightbox
                    photos={lightbox.photos}
                    initialIndex={lightbox.index}
                    onClose={() => setLightbox(null)}
                />
            )}
        </div>
    );
}

function formatMessage(text) {
    if (!text) return '';
    return text
        .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
        .replace(/\n/g, '<br />')
        .replace(/• /g, '&bull; ');
}
