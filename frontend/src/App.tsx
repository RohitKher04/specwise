import { useEffect, useState } from "react";
import { Link, Route, Routes } from "react-router-dom";

type HealthState = "checking" | "ok" | "error";

function HomePage() {
  const [health, setHealth] = useState<HealthState>("checking");

  useEffect(() => {
    const apiBase = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000/api/v1";
    const rootUrl = apiBase.replace(/\/api\/v1\/?$/, "");

    fetch(`${rootUrl}/health`)
      .then((res) => (res.ok ? setHealth("ok") : setHealth("error")))
      .catch(() => setHealth("error"));
  }, []);

  return (
    <main style={{ maxWidth: "var(--max-width)", margin: "2rem auto", padding: "0 1rem" }}>
      <h1>Spec Wise</h1>
      <p style={{ color: "var(--color-text-muted)", marginTop: "0.5rem" }}>
        Step 01 Baseline — React + FastAPI + Supabase
      </p>
      <p style={{ marginTop: "1rem" }}>
        Backend &amp; Supabase status:{" "}
        <strong
          style={{
            color:
              health === "ok"
                ? "var(--color-success)"
                : health === "error"
                ? "var(--color-error)"
                : "var(--color-text-muted)",
          }}
        >
          {health === "checking"
            ? "Checking..."
            : health === "ok"
            ? "Connected (ok)"
            : "Unavailable (check backend / .env)"}
        </strong>
      </p>
    </main>
  );
}

export default function App() {
  return (
    <>
      <header
        style={{
          background: "var(--color-surface)",
          borderBottom: "1px solid var(--color-border)",
          padding: "0.75rem 1rem",
        }}
      >
        <nav
          style={{
            maxWidth: "var(--max-width)",
            margin: "0 auto",
            display: "flex",
            gap: "1rem",
          }}
        >
          <Link to="/">Home</Link>
          <Link to="/products">Products</Link>
          <Link to="/login">Login</Link>
        </nav>
      </header>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/products" element={<p style={{ padding: "2rem" }}>Products placeholder (Amisha)</p>} />
        <Route path="/login" element={<p style={{ padding: "2rem" }}>Login placeholder (Rohit)</p>} />
      </Routes>
    </>
  );
}