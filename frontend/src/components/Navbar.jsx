import { Link, useNavigate } from "react-router-dom";

export default function Navbar() {
  const navigate = useNavigate();

  function handleLogout() {
    localStorage.removeItem("token");
    navigate("/");
  }

  return (
    <nav className="bg-blue-700 px-6 py-3 text-white shadow" aria-label="Main navigation">
      <div className="mx-auto flex max-w-6xl items-center justify-between">
        <Link to="/dashboard" className="text-xl font-bold tracking-wide hover:opacity-90">
          FailSafe
        </Link>
        <div className="flex gap-6 text-sm">
          <Link to="/dashboard" className="hover:underline">Dashboard</Link>
          <Link to="/students" className="hover:underline">Students</Link>
          <button onClick={handleLogout} className="hover:underline">Logout</button>
        </div>
      </div>
    </nav>
  );
}
