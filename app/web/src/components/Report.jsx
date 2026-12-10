import { useEffect, useRef, useState } from "react";
import * as pdfjs from "pdfjs-dist";
import workerUrl from "pdfjs-dist/build/pdf.worker.min.mjs?url";

pdfjs.GlobalWorkerOptions.workerSrc = workerUrl;

// The report is a static file: put the PDF at app/web/public/report.pdf and it is served at /report.pdf.
// Pages are drawn with pdf.js, so the report shows the same way in every browser, phones included.
const URL_PDF = "/report.pdf";

export default function Report() {
  const [state, setState] = useState("loading"); // loading | ok | missing
  const pagesRef = useRef(null);

  useEffect(() => {
    let cancelled = false;
    let doc;
    (async () => {
      try {
        doc = await pdfjs.getDocument(URL_PDF).promise;
      } catch {
        if (!cancelled) setState("missing");
        return;
      }
      if (cancelled) return;
      setState("ok");
      const box = pagesRef.current;
      box.replaceChildren();
      const width = box.clientWidth;
      const ratio = window.devicePixelRatio || 1;
      for (let n = 1; n <= doc.numPages && !cancelled; n++) {
        const page = await doc.getPage(n);
        const scale = width / page.getViewport({ scale: 1 }).width;
        const viewport = page.getViewport({ scale: scale * ratio });
        const canvas = document.createElement("canvas");
        canvas.width = viewport.width;
        canvas.height = viewport.height;
        canvas.className = "pdf-page";
        canvas.setAttribute("aria-label", `Report, page ${n}`);
        box.appendChild(canvas);
        await page.render({ canvasContext: canvas.getContext("2d"), viewport }).promise;
      }
    })();
    return () => {
      cancelled = true;
      doc?.destroy();
    };
  }, []);

  return (
    <article className="report">
      <div className="project-head">
        <div>
          <h1>Report</h1>
          <p>The 5-page project report: data, method, evaluation and limitations.</p>
        </div>
        {state === "ok" && (
          <div className="report-actions">
            <a className="btn-light" href={URL_PDF} target="_blank" rel="noreferrer">Open in a new tab</a>
            <a className="btn-red" href={URL_PDF} download="PitWall_AI_report.pdf">Download PDF</a>
          </div>
        )}
      </div>

      {state === "loading" && <div className="pdf-missing">Loading the report…</div>}
      {state === "missing" && (
        <div className="pdf-missing">
          <p className="empty-title">The report is not online yet.</p>
          <p>
            Put the PDF at <code>app/web/public/report.pdf</code>: it appears here and can be downloaded.
          </p>
        </div>
      )}
      <div ref={pagesRef} className="pdf-pages" hidden={state !== "ok"} />
    </article>
  );
}
