import { useEffect, useState } from "react";
import { listMusic, listVoices, synthesize } from "../api";

export default function Synthesize() {
  const [voices, setVoices] = useState<string[]>([]);
  const [music, setMusic] = useState<string[]>([]);
  const [voice, setVoice] = useState("");
  const [intro, setIntro] = useState("");
  const [outro, setOutro] = useState("");
  const [script, setScript] = useState(localStorage.getItem("lastScript") ?? "");
  const [audioUrl, setAudioUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    listVoices().then((v) => {
      setVoices(v);
      if (v.length > 0) setVoice(v[0]);
    });
    listMusic().then(setMusic);
  }, []);

  const dialogueSpeakers = Array.from(
    new Set(Array.from(script.matchAll(/\[SPEAKER:\s*([a-zA-Z0-9_-]+)\s*\]/g)).map((m) => m[1]))
  );
  const missingVoices = dialogueSpeakers.filter((s) => !voices.includes(s));

  async function onSynthesize() {
    setBusy(true);
    setError("");
    setAudioUrl("");
    try {
      const url = await synthesize({
        script,
        default_voice: voice,
        intro_music: intro || null,
        outro_music: outro || null,
      });
      setAudioUrl(url);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <h1>Synthesize Audio</h1>

      <label>Script</label>
      <textarea value={script} onChange={(e) => setScript(e.target.value)} />

      {dialogueSpeakers.length > 0 && (
        <p style={{ color: missingVoices.length ? "#f87171" : "#a5b4fc" }}>
          Detected speakers: {dialogueSpeakers.join(", ")}
          {missingVoices.length > 0 && ` — missing voices: ${missingVoices.join(", ")}`}
        </p>
      )}

      <div className="row">
        <div>
          <label>Default / narrator voice</label>
          <select value={voice} onChange={(e) => setVoice(e.target.value)}>
            {voices.map((v) => <option key={v}>{v}</option>)}
          </select>
        </div>
        <div>
          <label>Intro music (optional)</label>
          <select value={intro} onChange={(e) => setIntro(e.target.value)}>
            <option value="">— none —</option>
            {music.map((m) => <option key={m}>{m}</option>)}
          </select>
        </div>
        <div>
          <label>Outro music (optional)</label>
          <select value={outro} onChange={(e) => setOutro(e.target.value)}>
            <option value="">— none —</option>
            {music.map((m) => <option key={m}>{m}</option>)}
          </select>
        </div>
      </div>

      <button onClick={onSynthesize} disabled={busy || !script || !voice || missingVoices.length > 0}>
        {busy ? "Synthesizing… (can take several minutes on CPU)" : "Generate Podcast"}
      </button>

      {error && <div className="error">{error}</div>}

      {audioUrl && (
        <>
          <h2>Result</h2>
          <audio controls src={audioUrl} />
          <p><a href={audioUrl} download style={{ color: "#a5b4fc" }}>Download</a></p>
        </>
      )}
    </div>
  );
}
