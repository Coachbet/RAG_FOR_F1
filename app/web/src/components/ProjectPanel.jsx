import { useEffect, useState } from "react";

const PIPELINE = [
  ["Question", "In English or French, about a rule or an incident."],
  ["Hybrid search", "Embeddings (FAISS) and keywords (BM25), fused. Top 4 passages."],
  ["Refusal gate", "Best match under the threshold: refuse, no LLM call."],
  ["Answer", "The LLM answers only from the passages and cites them."],
];

const TREE = `RAG_FOR_F1/
├─ app/
│  ├─ api.py          JSON API for this page
│  └─ web/            React front end, report in public/
├─ app.py             Gradio demo (HF Space)
├─ src/pitwall/
│  ├─ domain/         labels, entities
│  ├─ application/    RAG + classifier services
│  └─ infrastructure/ FAISS, BM25, Groq, model
├─ scripts/           fetch, prepare, index, eval
├─ data/sources/      links only, no FIA text
├─ eval/              questions + results
└─ notebooks/         training, figures`;

export default function ProjectPanel() {
  const [cfg, setCfg] = useState(null);
  useEffect(() => {
    fetch("/api/health")
      .then((r) => (r.ok ? r.json() : null))
      .then(setCfg)
      .catch(() => setCfg(null));
  }, []);

  return (
    <article className="project" aria-label="About the project">
      <div className="project-head">
        <div>
          <h1>The project</h1>
          <p>What PitWall AI does, the data behind it and how the repository is organised.</p>
        </div>
        <div className="panel-status">
          <span className={`dot ${cfg ? "on" : "off"}`} />
          {cfg ? `API online · ${cfg.llm}` : "API offline · run make api"}
        </div>
      </div>
      <div className="cards">

      <section>
        <h2><span className="num">01</span> The project</h2>
        <p>
          PitWall AI helps read Formula 1 incidents. A RAG assistant answers questions on the rules and on past
          stewards' decisions, with citations, and refuses when the documents don't cover the question. A
          classifier predicts the likely sanction for an incident description.
        </p>
      </section>

      <section>
        <h2><span className="num">02</span> The data</h2>
        <div className="stats">
          <div><b>3</b><span>FIA 2026 rulebooks</span></div>
          <div><b>~256</b><span>stewards' decisions</span></div>
          <div><b>~300</b><span>labelled incidents</span></div>
        </div>
        <ul className="plain">
          <li>Sporting Regulations, Driving Standards Guidelines, Penalty Guidelines.</li>
          <li>Decisions anonymised: drivers become Driver A and Driver B.</li>
          <li>Public FIA documents, linked and never redistributed: the repo holds only the links and the scripts that rebuild everything.</li>
        </ul>
      </section>

      <section>
        <h2><span className="num">03</span> How an answer is built</h2>
        <ol className="pipeline">
          {PIPELINE.map(([t, d]) => (
            <li key={t}><b>{t}</b><span>{d}</span></li>
          ))}
        </ol>
        <dl className="settings">
          <dt>LLM</dt><dd>{cfg?.llm ?? "openai/gpt-oss-120b"} on Groq</dd>
          <dt>Embeddings</dt><dd>{cfg?.embeddings ?? "multilingual-e5-small"}</dd>
          <dt>Refusal threshold</dt><dd>{(cfg?.min_score ?? 0.86).toFixed(2)}</dd>
        </dl>
      </section>

      <section>
        <h2><span className="num">04</span> The classifier</h2>
        <p>DistilBERT fine-tuned on past incidents, verdict removed from the input. Four outcomes:</p>
        <div className="labels">
          <span>no further action</span><span>reprimand</span><span>time penalty</span><span>heavier sanction</span>
        </div>
      </section>

      <section className="wide">
        <h2><span className="num">05</span> Repository</h2>
        <pre className="tree">{TREE}</pre>
      </section>

        <section className="wide limits">
          <h2><span className="num">06</span> Limitations and GDPR</h2>
          <div className="limits-grid">
            <div>
              <b>No named drivers</b>
              <p>
                A sanction linked to a name is personal data under the GDPR. Drivers, teams and stewards are removed
                before indexing, so PitWall AI cannot answer about a named driver or team.
              </p>
            </div>
            <div>
              <b>No harm to reputations</b>
              <p>
                A model can be wrong. Without names, a mistake can never attach a false sanction to a real person.
              </p>
            </div>
            <div>
              <b>Judge the incident, not the driver</b>
              <p>
                With names, the classifier would learn who is often penalised, or which stewards sat, instead of
                what happened on track.
              </p>
            </div>
            <div>
              <b>Rules and incidents only</b>
              <p>
                Race results, standings and driver careers are not in the documents: PitWall AI refuses those
                questions instead of guessing.
              </p>
            </div>
          </div>
        </section>
      </div>
      <p className="fineprint">
        Student project, ESSEC AIDAMS, Business Data Science. Not affiliated with the FIA or Formula 1. Decision
        support only: the stewards decide.
      </p>
    </article>
  );
}
