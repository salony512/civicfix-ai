import { useState, useEffect } from "react";
import { createRoot } from "react-dom/client";
import { MapContainer, TileLayer, CircleMarker, useMapEvents } from "react-leaflet";
import "leaflet/dist/leaflet.css";
import "./style.css";

const API = "http://127.0.0.1:8000";

async function api(path, options = {}, token) {
  const headers = { ...(token && { Authorization: `Bearer ${token}` }) };
  if (typeof options.body === "string") headers["Content-Type"] = "application/json";
  const res = await fetch(API + path, { ...options, headers });
  const data = await res.json();
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Please check your input");
  return data;
}

function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");
  const send = async (path) => {
    try {
      const data = await api(path, { method: "POST", body: JSON.stringify({ email, password }) });
      data.token ? onLogin(data) : setMessage("Registered. Now log in.");
    } catch (e) { setMessage(e.message); }
  };
  return <>
    <input placeholder="Email" value={email} onChange={e => setEmail(e.target.value)} />{" "}
    <input type="password" placeholder="Password (8+ characters)" value={password} onChange={e => setPassword(e.target.value)} />{" "}
    <button onClick={() => send("/auth/login")}>Log in</button>{" "}
    <button onClick={() => send("/auth/register")}>Register</button>
    <p>{message}</p>
  </>;
}

function Picker({ onPick }) {
  useMapEvents({ click: e => onPick(e.latlng) });
  return null;
}

function Dashboard({ token, role }) {
  const [list, setList] = useState([]);
  const [spot, setSpot] = useState(null);
  const [message, setMessage] = useState("");
  const refresh = () => api("/complaints", {}, token).then(setList).catch(e => setMessage(e.message));
  useEffect(() => { refresh(); }, []);

  const submit = async e => {
    e.preventDefault();
    const form = e.target;
    if (!spot) return setMessage("Click the map to mark the location");
    const body = new FormData(form);
    body.append("latitude", spot.lat);
    body.append("longitude", spot.lng);
    try {
      const c = await api("/complaints", { method: "POST", body }, token);
      setMessage(`Submitted. AI says: ${c.ai_label}`);
      form.reset(); setSpot(null); refresh();
    } catch (err) { setMessage(err.message); }
  };
  const setStatus = (id, status) =>
    api(`/complaints/${id}/status`, { method: "PATCH", body: JSON.stringify({ status }) }, token).then(refresh).catch(e => setMessage(e.message));

  return <>
    <MapContainer className="map" center={[22.6, 79]} zoom={5}>
      <TileLayer url="https://tile.openstreetmap.org/{z}/{x}/{y}.png" attribution="© OpenStreetMap contributors" />
      <Picker onPick={setSpot} />
      {spot && <CircleMarker center={spot} />}
      {list.map(c => <CircleMarker key={c.id} center={[c.latitude, c.longitude]} pathOptions={{ color: c.priority >= 70 ? "red" : "orange" }} />)}
    </MapContainer>
    {role === "citizen" && <form onSubmit={submit}>
      <select name="category"><option value="pothole">Pothole</option><option value="garbage">Garbage</option></select>
      <textarea name="description" placeholder="Describe the problem" minLength="5" required />
      <input type="file" name="photo" accept="image/*" required />
      <label><input type="checkbox" name="near_sensitive" value="true" /> Near a school or hospital</label>{" "}
      <button>Submit complaint</button>
    </form>}
    <p>{message}</p>
    <ul>{list.map(c => <li key={c.id}>
      <b>#{c.id} {c.category}</b>, priority {c.priority}, {c.reports} report(s), AI: {c.ai_label}
      <p>{c.description}</p>
      <img src={`${API}/uploads/${c.image}`} alt={c.category} />
      {role === "officer"
        ? <select value={c.status} onChange={e => setStatus(c.id, e.target.value)}><option value="open">Open</option><option value="in_progress">In progress</option><option value="resolved">Resolved</option></select>
        : <p>Status: {c.status}</p>}
    </li>)}</ul>
  </>;
}

function App() {
  const [user, setUser] = useState(null);
  return <><h1>CivicFix</h1>{user ? <Dashboard {...user} /> : <Login onLogin={setUser} />}</>;
}
createRoot(document.getElementById("root")).render(<App />);
