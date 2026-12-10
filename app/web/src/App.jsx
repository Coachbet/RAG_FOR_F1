import { useEffect, useState } from "react";
import CrestMarquee from "./components/CrestMarquee.jsx";
import Chat from "./components/Chat.jsx";
import ProjectPanel from "./components/ProjectPanel.jsx";
import Report from "./components/Report.jsx";

const PAGES = [
  ["chat", "Chat"],
  ["project", "The project"],
  ["report", "Report"],
];

// The page lives in the URL hash (#/chat, #/project, #/report) so a link opens the right page.
function currentPage() {
  const page = window.location.hash.replace("#/", "");
  return PAGES.some(([id]) => id === page) ? page : "chat";
}

// A waving chequered flag on its pole.
function Flag() {
  const cols = 6, rows = 4, w = 7, h = 7;
  const cells = [];
  for (let c = 0; c < cols; c++)
    for (let r = 0; r < rows; r++)
      if ((c + r) % 2 === 0) {
        const x = 6 + c * w;
        const wave = (cx) => Math.sin((cx - 6) / 9) * 3; // vertical shift along the flag
        const y0 = 3 + r * h;
        cells.push(
          <path key={`${c}-${r}`}
            d={`M${x} ${y0 + wave(x)} L${x + w} ${y0 + wave(x + w)} L${x + w} ${y0 + h + wave(x + w)} L${x} ${y0 + h + wave(x)} Z`} />
        );
      }
  const top = (x) => 3 + Math.sin((x - 6) / 9) * 3;
  const outline = `M6 ${top(6)} ${Array.from({ length: 13 }, (_, k) => 6 + k * 3.5).map((x) => `L${x} ${top(x)}`).join(" ")}
    L48 ${top(48) + 28} ${Array.from({ length: 13 }, (_, k) => 48 - k * 3.5).map((x) => `L${x} ${top(x) + 28}`).join(" ")} Z`;
  return (
    <svg className="flag" viewBox="0 0 52 46" aria-hidden="true">
      <rect x="3" y="1" width="3" height="44" rx="1.5" fill="#fff" />
      <path d={outline} fill="#fff" />
      <g fill="#15151e">{cells}</g>
      <path d={outline} fill="none" stroke="#fff" strokeWidth="1" />
    </svg>
  );
}

export default function App() {
  const [page, setPage] = useState(currentPage);
  useEffect(() => {
    const onHash = () => setPage(currentPage());
    window.addEventListener("hashchange", onHash);
    return () => window.removeEventListener("hashchange", onHash);
  }, []);

  return (
    <div className="page">
      <div className="bg-checker" aria-hidden="true" />
      <CrestMarquee />
      <header className="topbar">
        <div className="topbar-left">
          <a className="brand" href="#/chat">
            <Flag />
            <span className="brand-name">
              PITWALL <em>AI</em>
            </span>
          </a>
          <nav className="menu">
            {PAGES.map(([id, label]) => (
              <a key={id} href={`#/${id}`} className={page === id ? "active" : ""}>
                {label}
              </a>
            ))}
          </nav>
        </div>
        <span className="brand-tag">Formula 1 penalty analyst</span>
      </header>
      <div className="checker" aria-hidden="true" />
      <main className={`layout layout-${page}`}>
        {/* the chat stays mounted so a pending answer is not lost when you switch pages */}
        <div className="view" hidden={page !== "chat"}>
          <Chat />
        </div>
        {page === "project" && <ProjectPanel />}
        {page === "report" && <Report />}
      </main>
    </div>
  );
}
