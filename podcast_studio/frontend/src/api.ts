export async function generateScript(params: {
  source_text: string;
  tone: string;
  target_minutes: number;
  emphasis: string;
  speakers?: string[];
}): Promise<string> {
  const r = await fetch("/api/generate-script", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!r.ok) throw new Error(await r.text());
  return (await r.json()).script;
}

export async function listVoices(): Promise<string[]> {
  const r = await fetch("/api/voices");
  return (await r.json()).voices;
}

export async function uploadVoice(name: string, file: File): Promise<string> {
  const fd = new FormData();
  fd.append("name", name);
  fd.append("sample", file);
  const r = await fetch("/api/voices", { method: "POST", body: fd });
  if (!r.ok) throw new Error(await r.text());
  return (await r.json()).name;
}

export async function listMusic(): Promise<string[]> {
  const r = await fetch("/api/music");
  return (await r.json()).tracks;
}

export async function uploadMusic(name: string, file: File): Promise<string> {
  const fd = new FormData();
  fd.append("name", name);
  fd.append("track", file);
  const r = await fetch("/api/music", { method: "POST", body: fd });
  if (!r.ok) throw new Error(await r.text());
  return (await r.json()).name;
}

export async function synthesize(params: {
  script: string;
  default_voice: string;
  intro_music?: string | null;
  outro_music?: string | null;
}): Promise<string> {
  const r = await fetch("/api/synthesize", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(params),
  });
  if (!r.ok) throw new Error(await r.text());
  return (await r.json()).audio_url;
}
