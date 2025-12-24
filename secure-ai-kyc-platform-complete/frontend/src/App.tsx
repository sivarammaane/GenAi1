import React, { createContext, useContext, useEffect, useState } from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";

/* ------------------------------------------------------------------
   Types
------------------------------------------------------------------ */
type User = {
  username: string;
  role: string;
  token: string;
};

type AuthContextType = {
  user: User | null;
  login: (user: User) => void;
  logout: () => void;
};

/* ------------------------------------------------------------------
   Auth Context
------------------------------------------------------------------ */
const AuthContext = createContext<AuthContextType | undefined>(undefined);

const useAuth = () => {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
};

/* ------------------------------------------------------------------
   Auth Provider
------------------------------------------------------------------ */
const AuthProvider: React.FC<{ children: React.ReactNode }> = ({
  children,
}) => {
  const [user, setUser] = useState<User | null>(null);

  useEffect(() => {
    const stored = localStorage.getItem("auth_user");
    if (stored) setUser(JSON.parse(stored));
  }, []);

  const login = (u: User) => {
    localStorage.setItem("auth_user", JSON.stringify(u));
    setUser(u);
  };

  const logout = () => {
    localStorage.removeItem("auth_user");
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};

/* ------------------------------------------------------------------
   Protected Route
------------------------------------------------------------------ */
const ProtectedRoute: React.FC<{ children: JSX.Element }> = ({
  children,
}) => {
  const { user } = useAuth();
  if (!user) return <Navigate to="/login" replace />;
  return children;
};

/* ------------------------------------------------------------------
   Pages (Minimal, Production-Clean)
------------------------------------------------------------------ */
const LoginPage: React.FC = () => {
  const { login } = useAuth();
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  const handleLogin = async () => {
    setError("");
    try {
      const form = new URLSearchParams();
      form.append("username", username);
      form.append("password", password);

      const res = await fetch("/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
        body: form,
      });

      if (!res.ok) throw new Error("Invalid credentials");

      const data = await res.json();
      login({
        username,
        role: data.role,
        token: data.access_token,
      });
    } catch (e: any) {
      setError(e.message);
    }
  };

  return (
    <div style={{ maxWidth: 400, margin: "80px auto" }}>
      <h2>Secure AI KYC – Login</h2>
      <input
        placeholder="Username"
        value={username}
        onChange={(e) => setUsername(e.target.value)}
        style={{ width: "100%", marginBottom: 8 }}
      />
      <input
        type="password"
        placeholder="Password"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
        style={{ width: "100%", marginBottom: 8 }}
      />
      <button onClick={handleLogin} style={{ width: "100%" }}>
        Login
      </button>
      {error && <p style={{ color: "red" }}>{error}</p>}
    </div>
  );
};

const Dashboard: React.FC = () => {
  const { user, logout } = useAuth();

  return (
    <div style={{ padding: 20 }}>
      <h2>Welcome, {user?.username}</h2>
      <p>Role: {user?.role}</p>

      <ul>
        <li>✔ Upload KYC documents</li>
        <li>✔ Track verification status</li>
        <li>✔ View audit-ready decisions</li>
      </ul>

      <button onClick={logout}>Logout</button>
    </div>
  );
};

const UploadKYC: React.FC = () => {
  const { user } = useAuth();
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<string>("");

  const upload = async () => {
    if (!file || !user) return;

    const form = new FormData();
    form.append("file", file);
    form.append("document_type", "PASSPORT");

    const res = await fetch("/kyc/upload", {
      method: "POST",
      headers: {
        Authorization: `Bearer ${user.token}`,
      },
      body: form,
    });

    const data = await res.json();
    setStatus(data.status);
  };

  return (
    <div style={{ padding: 20 }}>
      <h2>Upload KYC Document</h2>
      <input type="file" onChange={(e) => setFile(e.target.files?.[0] || null)} />
      <br /><br />
      <button onClick={upload}>Upload</button>

      {status && <p>KYC Status: <b>{status}</b></p>}
    </div>
  );
};

/* ------------------------------------------------------------------
   App Root
------------------------------------------------------------------ */
const App: React.FC = () => {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          <Route path="/login" element={<LoginPage />} />

          <Route
            path="/"
            element={
              <ProtectedRoute>
                <Dashboard />
              </ProtectedRoute>
            }
          />

          <Route
            path="/kyc/upload"
            element={
              <ProtectedRoute>
                <UploadKYC />
              </ProtectedRoute>
            }
          />
        </Routes>
      </Router>
    </AuthProvider>
  );
};

export default App;
