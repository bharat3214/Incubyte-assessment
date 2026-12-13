import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export function Navbar() {
  const { user, isAdmin, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="bg-blue-700 text-white shadow-md">
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between">
          <Link to="/" className="flex items-center gap-2 text-xl font-bold tracking-tight">
            🎟️ TicketHub
          </Link>
          <div className="flex items-center gap-4 text-sm font-medium">
            {user ? (
              <>
                <Link to="/" className="hover:text-blue-200 transition-colors">Events</Link>
                <Link to="/my-bookings" className="hover:text-blue-200 transition-colors">My Bookings</Link>
                {isAdmin && (
                  <Link to="/admin" className="hover:text-blue-200 transition-colors">Admin</Link>
                )}
                <span className="text-blue-200 text-xs">({user.email})</span>
                <button
                  onClick={handleLogout}
                  className="rounded-lg bg-white/10 px-3 py-1.5 hover:bg-white/20 transition-colors"
                >
                  Logout
                </button>
              </>
            ) : (
              <>
                <Link to="/login" className="hover:text-blue-200 transition-colors">Login</Link>
                <Link
                  to="/register"
                  className="rounded-lg bg-white text-blue-700 px-3 py-1.5 font-semibold hover:bg-blue-50 transition-colors"
                >
                  Register
                </Link>
              </>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
}
