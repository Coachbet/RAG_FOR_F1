import { useEffect, useRef, useState } from "react";

const STORAGE_KEY = "pitwall.chat.v1";
const SESSION = Date.now().toString(36);
const EXAMPLES = [
  "What must an overtaking car achieve on the inside of a corner?",
  "What is the baseline penalty for causing a collision in the race?",
  "What is the 2026 cost cap for teams?",
];

function loadHistory() {
  try {
    return JSON.parse(localStorage.getItem(STORAGE_KEY)) || [];
  } catch {
    return [];
  }
}

function saveHistory(messages) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(messages.slice(-200)));
  } catch {
    /* storage unavailable: the chat still works for this visit */
  }
}

// Minimal rendering of the LLM's markdown: paragraphs, "- " bullets and **bold**.
function inline(text) {
  return text.split(/(\*\*[^*]+\*\*)/g).map((part, k) =>
    part.startsWith("**") && part.endsWith("**") ? <strong key={k}>{part.slice(2, -2)}</strong> : part
  );
}
function RichText({ text }) {
  const blocks = [];
  let list = null;
  text.split("\n").forEach((line, k) => {
    const bullet = line.match(/^\s*[-*•]\s+(.*)/);
    if (bullet) {
      if (!list) blocks.push((list = { items: [], key: k }));
      list.items.push(bullet[1]);
    } else {
      list = null;
      if (line.trim()) blocks.push({ text: line, key: k });
    }
  });
  return blocks.map((b) =>
    b.items ? (
      <ul key={b.key}>{b.items.map((it, j) => <li key={j}>{inline(it)}</li>)}</ul>
    ) : (
      <p key={b.key}>{inline(b.text)}</p>
    )
  );
}

function Status({ m }) {
  if (m.error) return <span className="chip chip-error">Unavailable</span>;
  if (m.refused && m.refusal_reason === "low_score")
    return (
      <span className="chip chip-refused">
        Refused before the LLM · best match {m.best_score.toFixed(2)} &lt; {m.threshold.toFixed(2)}
      </span>
    );
  if (m.refused) return <span className="chip chip-refused">Refused by the LLM · not in the documents</span>;
  return (
    <span className="chip chip-ok">
      Answered from {m.citations.length} document{m.citations.length === 1 ? "" : "s"} · {m.latency_ms} ms
    </span>
  );
}

function Message({ m }) {
  if (m.role === "user")
    return (
      <div className="msg msg-user">
        <div className="bubble">{m.text}</div>
      </div>
    );
  return (
    <div className="msg msg-bot">
      <div className="avatar" aria-hidden="true">PW</div>
      <div className="bubble">
        <Status m={m} />
        <div className="msg-text">{m.error ? <p>{m.error}</p> : <RichText text={m.text} />}</div>
        {m.citations?.length > 0 && (
          <ol className="sources">
            {m.citations.map((c) => (
              <li key={c.doc_id}>
                <a href={c.url} target="_blank" rel="noreferrer">{c.title}</a>
                <code>{c.doc_id}</code>
                <span className="score">{c.score.toFixed(2)}</span>
              </li>
            ))}
          </ol>
        )}
      </div>
    </div>
  );
}

export default function Chat() {
  const [messages, setMessages] = useState(loadHistory);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [slow, setSlow] = useState(false); // the current answer takes longer than usual
  const [ready, setReady] = useState(null); // null = unknown, false = server still loading, true = ready
  const endRef = useRef(null);

  // Ask the server whether the model is loaded; poll until it is.
  useEffect(() => {
    let timer;
    let stop = false;
    const check = () =>
      fetch("/api/health")
        .then((r) => (r.ok ? r.json() : null))
        .then((h) => {
          if (stop) return;
          const ok = Boolean(h && h.ready !== false);
          setReady(h ? ok : null);
          if (!ok) timer = setTimeout(check, 3000);
        })
        .catch(() => !stop && (timer = setTimeout(check, 5000)));
    check();
    return () => {
      stop = true;
      clearTimeout(timer);
    };
  }, []);

  useEffect(() => {
    if (!busy) return setSlow(false);
    const t = setTimeout(() => setSlow(true), 4000);
    return () => clearTimeout(t);
  }, [busy]);

  useEffect(() => {
    saveHistory(messages);
    endRef.current?.scrollIntoView({ behavior: "smooth", block: "end" });
  }, [messages, busy]);

  async function send(question) {
    const q = question.trim();
    if (!q || busy) return;
    setDraft("");
    setMessages((ms) => [...ms, { role: "user", text: q, session: SESSION, at: Date.now() }]);
    setBusy(true);
    let reply;
    try {
      const res = await fetch("/api/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: q }),
      });
      reply = res.ok ? await res.json() : { error: `The API answered ${res.status}. Is \`make api\` running?` };
    } catch {
      reply = { error: "Cannot reach the API. Start it with `make api`." };
    }
    if (!reply.error) setReady(true); // an answer came back: the model is loaded
    setMessages((ms) => [...ms, { role: "bot", ...reply, session: SESSION, at: Date.now() }]);
    setBusy(false);
  }

  // A divider marks where the earlier visits end and this one starts.
  const rendered = [];
  messages.forEach((m, k) => {
    const prev = messages[k - 1];
    if (k === 0 && m.session !== SESSION) rendered.push(<Divider key="d-old" label="Earlier conversations" />);
    if (prev && prev.session !== SESSION && m.session === SESSION)
      rendered.push(<Divider key={`d-${k}`} label="This session" />);
    rendered.push(<Message key={k} m={m} />);
  });

  return (
    <section className="chat" aria-label="Ask PitWall AI">
      <div className="chat-head">
        <div>
          <h1>Ask the rules</h1>
          <p>Answers come only from public FIA documents, with their sources. If they don't cover it, PitWall AI says so.</p>
        </div>
        {messages.length > 0 && (
          <button className="ghost" onClick={() => setMessages([])} disabled={busy}>
            Clear history
          </button>
        )}
      </div>

      {ready === false && messages.length > 0 && (
        <div className="warmup">Warming up the engine: the first answer can take up to 30 seconds.</div>
      )}
      <div className="chat-log">
        {messages.length === 0 && (
          <div className="empty">
            <p className="empty-title">Lights out. Ask anything about the regulations or a past incident.</p>
            <p className="empty-note">
              {ready === false
                ? "Warming up the engine: the model is loading, the first answer can take up to 30 seconds."
                : "The first answer after a quiet period can take up to 30 seconds while the server wakes up. The next ones take a second or two."}
            </p>
            <div className="examples">
              {EXAMPLES.map((e) => (
                <button key={e} onClick={() => send(e)}>{e}</button>
              ))}
            </div>
          </div>
        )}
        {rendered}
        {busy && (
          <div className="msg msg-bot">
            <div className="avatar" aria-hidden="true">PW</div>
            <div className="bubble typing">
              <span /><span /><span />
              {slow && <em>Waking up the server, the first answer can take up to 30 seconds…</em>}
            </div>
          </div>
        )}
        <div ref={endRef} />
      </div>

      <form
        className="composer"
        onSubmit={(e) => {
          e.preventDefault();
          send(draft);
        }}
      >
        <textarea
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              send(draft);
            }
          }}
          placeholder="e.g. Can a driver be penalised for leaving the track and gaining an advantage?"
          rows={1}
        />
        <button type="submit" disabled={busy || !draft.trim()}>
          Send
        </button>
      </form>
    </section>
  );
}

function Divider({ label }) {
  return (
    <div className="divider">
      <span>{label}</span>
    </div>
  );
}
