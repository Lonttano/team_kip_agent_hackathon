import { useEffect, useState } from "react";
import { listMusic, uploadMusic } from "../api";

export default function Music() {
  const [tracks, setTracks] = useState<string[]>([]);
  const [name, setName] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function refresh() {
    setTracks(await listMusic());
  }
  useEffect(() => { refresh(); }, []);

  async function onUpload() {
    if (!file || !name) return;
    setBusy(true);
    setError("");
    try {
      await uploadMusic(name, file);
      setName("");
      setFile(null);
      await refresh();
    } catch (e: any) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <h1>Music Library</h1>
      <p>Upload music tracks to use as intro/outro beds. MP3, WAV, M4A, or OGG.</p>

      <label>Track name</label>
      <input value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. upbeat_intro" />

      <label>Audio file</label>
      <input type="file" accept="audio/*" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />

      <button onClick={onUpload} disabled={busy || !file || !name}>
        {busy ? "Uploading…" : "Add Track"}
      </button>

      {error && <div className="error">{error}</div>}

      <h2>Available tracks</h2>
      {tracks.length === 0 ? <p>No music yet.</p> : <ul>{tracks.map((t) => <li key={t}>{t}</li>)}</ul>}
    </div>
  );
}
