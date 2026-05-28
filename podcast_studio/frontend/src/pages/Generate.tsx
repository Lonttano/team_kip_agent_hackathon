import { useState } from "react";
import { generateScript } from "../api";

export default function Generate() {
  const [text, setText] = useState("");
  const [tone, setTone] = useState("casual");
  const [minutes, setMinutes] = useState(10);
  const [emphasis, setEmphasis] = useState("");
  const [dialogue, setDialogue] = useState(false);
  const [speakers, setSpeakers] = useState("host, guest");
  const [script, setScript] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function onGenerate() {
    setLoading(true);
    setError("");
    try {
      const speakerList = dialogue
        ? speakers.split(",").map((s) => s.trim()).filter(Boolean)
        : undefined;
      const s = await generateScript({
        source_text: text,
        tone,
        target_minutes: minutes,
        emphasis,
        speakers: speakerList,
      });
      setScript(s);
      localStorage.setItem("lastScript", s);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div>
      <h1>Generate Podcast Script</h1>

      <label>Source text</label>
      <textarea value={text} onChange={(e) => setText(e.target.value)} placeholder="Paste an article, blog post, notes…" />

      <div className="row">
        <div>
          <label>Tone</label>
          <select value={tone} onChange={(e) => setTone(e.target.value)}>
            <option>casual</option>
            <option>professional</option>
            <option>educational</option>
            <option>energetic</option>
            <option>storytelling</option>
          </select>
        </div>
        <div>
          <label>Target minutes</label>
          <input type="number" min={2} max={60} value={minutes} onChange={(e) => setMinutes(+e.target.value)} />
        </div>
      </div>

      <label>Emphasis points (optional)</label>
      <input value={emphasis} onChange={(e) => setEmphasis(e.target.value)} placeholder="Key takeaways to highlight" />

      <label style={{ display: "flex", alignItems: "center", gap: "0.5rem" }}>
        <input type="checkbox" checked={dialogue} onChange={(e) => setDialogue(e.target.checked)} style={{ width: "auto" }} />
        Multi-speaker dialogue
      </label>

      {dialogue && (
        <>
          <label>Speaker names (comma-separated, must match voice names)</label>
          <input value={speakers} onChange={(e) => setSpeakers(e.target.value)} placeholder="host, guest" />
        </>
      )}

      <button onClick={onGenerate} disabled={loading || !text}>
        {loading ? "Generating…" : "Generate Script"}
      </button>

      {error && <div className="error">{error}</div>}

      {script && (
        <>
          <h2>Generated script</h2>
          <pre>{script}</pre>
          <p>Saved. Continue to <b>Synthesize</b>.</p>
        </>
      )}
    </div>
  );
}
