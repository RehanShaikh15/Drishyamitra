import { Link, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

export default function Navbar() {
    const { user, logout } = useAuth();
    const location = useLocation();

    return (
        <nav className="navbar" id="main-navbar">
            <Link to="/dashboard" className="navbar-brand gradient-text">
                Drishyamitra
            </Link>

            <div className="navbar-nav">
                <Link
                    to="/dashboard"
                    className={`nav-link ${location.pathname === '/dashboard' ? 'active' : ''}`}
                    id="nav-dashboard"
                >
                    📸 Gallery
                </Link>
                <Link
                    to="/chat"
                    className={`nav-link ${location.pathname === '/chat' ? 'active' : ''}`}
                    id="nav-chat"
                >
                    💬 Chat
                </Link>

                <div className="nav-user">
                    <div className="nav-avatar">
                        {user?.username?.charAt(0).toUpperCase() || '?'}
                    </div>
                    <span>{user?.username}</span>
                </div>

                <button
                    id="logout-btn"
                    className="btn btn-secondary btn-sm"
                    onClick={logout}
                >
                    Logout
                </button>
            </div>
        </nav>
    );
}
