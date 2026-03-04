import { useState, useEffect } from 'react';
import { deliveryAPI } from '../services/api';

export default function DeliveryHistory() {
    const [deliveries, setDeliveries] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const load = async () => {
            try {
                const res = await deliveryAPI.history();
                setDeliveries(res.data.deliveries);
            } catch (err) {
                console.error('Failed to load delivery history:', err);
            } finally {
                setLoading(false);
            }
        };
        load();
    }, []);

    if (loading) {
        return <div className="empty-state"><div className="loading-spinner" /></div>;
    }

    if (deliveries.length === 0) {
        return (
            <div className="glass-card" style={{ padding: 'var(--space-lg)', marginBottom: 'var(--space-xl)' }}>
                <div className="empty-state">
                    <div className="empty-icon">📬</div>
                    <h3 className="empty-title">No deliveries yet</h3>
                    <p className="empty-text">Use the chat to send photos via email or WhatsApp</p>
                </div>
            </div>
        );
    }

    return (
        <div className="glass-card" style={{ padding: 'var(--space-lg)', marginBottom: 'var(--space-xl)', overflow: 'auto' }}>
            <h3 style={{ marginBottom: 'var(--space-md)', fontWeight: 600 }}>📬 Delivery History</h3>
            <table className="delivery-table" id="delivery-table">
                <thead>
                    <tr>
                        <th>Method</th>
                        <th>Recipient</th>
                        <th>Person</th>
                        <th>Photos</th>
                        <th>Status</th>
                        <th>Time</th>
                    </tr>
                </thead>
                <tbody>
                    {deliveries.map((d) => (
                        <tr key={d.id}>
                            <td>
                                <span className="badge badge-primary">
                                    {d.method === 'email' ? '📧' : '💬'} {d.method}
                                </span>
                            </td>
                            <td>{d.recipient}</td>
                            <td>{d.person_name}</td>
                            <td>{d.photo_count}</td>
                            <td>
                                <span className={`badge ${d.status === 'sent' ? 'badge-success' : d.status === 'failed' ? 'badge-error' : 'badge-warning'}`}>
                                    {d.status}
                                </span>
                            </td>
                            <td style={{ fontSize: '0.8rem' }}>
                                {new Date(d.timestamp).toLocaleString()}
                            </td>
                        </tr>
                    ))}
                </tbody>
            </table>
        </div>
    );
}
