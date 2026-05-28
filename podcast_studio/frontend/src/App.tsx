import { NavLink, Route, Routes, Navigate } from "react-router-dom";
import Generate from "./pages/Generate";
import VoiceTrain from "./pages/VoiceTrain";
import Music from "./pages/Music";
import Synthesize from "./pages/Synthesize";

export default function App() {
  return (
    <>
      <nav>
        <NavLink to="/generate">1. Script</NavLink>
        <NavLink to="/voices">2. Voices</NavLink>
        <NavLink to="/music">3. Music</NavLink>
        <NavLink to="/synthesize">4. Synthesize</NavLink>
      </nav>
      <main>
        <Routes>
          <Route path="/" element={<Navigate to="/generate" />} />
          <Route path="/generate" element={<Generate />} />
          <Route path="/voices" element={<VoiceTrain />} />
          <Route path="/music" element={<Music />} />
          <Route path="/synthesize" element={<Synthesize />} />
        </Routes>
      </main>
    </>
  );
}
