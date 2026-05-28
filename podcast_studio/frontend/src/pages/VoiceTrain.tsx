import { useEffect, useState } from "react";
import { listVoices, uploadVoice } from "../api";

export default function VoiceTrain() {
  const [voices, setVoices] = useState<string[]>([]);
  const [name, setName] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function refresh() {
    setVoices(await listVoices());
  }

  useEffect(() => {
    refresh();
  }, []);

  async function onUpload() {
    if (!file || !name) return;
    setBusy(true);
    setError("");
    try {
      await uploadVoice(name, file);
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
      <h1>Train Your Voice</h1>
      <p>
        Upload a clean WAV recording of yourself (or anyone) speaking for at least
        <b> 6 seconds</b>. Longer is better — 30-60 seconds of varied speech gives the best clone.
        No background noise, no music.
      </p>

      <label>Voice name</label>
      <input value={name} onChange={(e) => setName(e.target.value)} placeholder="e.g. my_voice" />

      <label>WAV sample</label>
      <input type="file" accept="audio/wav,audio/x-wav" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />

      <button onClick={onUpload} disabled={busy || !file || !name}>
        {busy ? "Uploading…" : "Add Voice"}
      </button>

      {error && <div className="error">{error}</div>}

      <h2>Trained voices</h2>
      {voices.length === 0 ? <p>No voices yet.</p> : <ul>{voices.map((v) => <li key={v}>{v}</li>)}</ul>}
    </div>
  );
}
