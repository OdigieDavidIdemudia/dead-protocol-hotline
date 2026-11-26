// Workspace extras, all driven by what the server returned:
//  1. hover/focus a byte range in a transcript line to read what those bytes are,
//  2. edit the recorded response and let the server-side parser report what broke,
//  3. download the annotated exchange as a dossier.
// Nothing here invents annotation: labels and explanations arrive in the payload.
(function () {
  const transcript = document.getElementById("ws-transcript");
  if (!transcript) return;

  const decodeBar = document.getElementById("ws-decode");
  const decodeLabel = document.getElementById("ws-decode-label");
  const decodeBytes = document.getElementById("ws-decode-bytes");
  const decodeText = document.getElementById("ws-decode-text");
  const hint = document.getElementById("ws-hint");
  const decodedEl = document.getElementById("ws-decoded");
  const breakPanel = document.getElementById("ws-break");
  const breakText = document.getElementById("ws-break-text");
  const breakState = document.getElementById("ws-break-state");
  const breakResult = document.getElementById("ws-break-result");
  const breakReset = document.getElementById("ws-break-reset");
  const exportBox = document.getElementById("ws-export");
  const exportMd = document.getElementById("ws-export-md");
  const exportJson = document.getElementById("ws-export-json");

  const GLYPH = { "\r": "\u240d", "\n": "\u240a", "\t": "\u21e5" };
  const glyphs = (text) => text.replace(/[\r\n\t]/g, (c) => GLYPH[c]);

  let current = null; // { data, request }
  let original = "";
  let timer = null;
  let sequence = 0;

  // ---- 1. hover to decode -------------------------------------------------

  function showSegment(seg) {
    decodeLabel.textContent = seg.label;
    decodeBytes.textContent = `${seg.bytes} B`;
    decodeText.textContent = seg.explain;
    decodeBar.hidden = false;
  }

  function decorate(data) {
    const rows = transcript.querySelectorAll(".tline");
    let any = false;
    data.steps.forEach((step, index) => {
      const row = rows[index];
      const segments = step.segments || [];
      if (!row || !segments.length) return;
      const rawEl = row.querySelector(".tline__raw");
      rawEl.textContent = "";
      segments.forEach((seg) => {
        const span = document.createElement("span");
        span.className = `seg seg--${seg.kind}`;
        span.tabIndex = 0;
        span.textContent = seg.text === "" ? "\u2205" : glyphs(seg.text);
        span.title = seg.label;
        const show = () => showSegment(seg);
        span.addEventListener("mouseenter", show);
        span.addEventListener("focus", show);
        rawEl.appendChild(span);
      });
      any = true;
    });
    hint.hidden = !any;
    decodeBar.hidden = true;
  }

  // Decoded-menu row -> the transcript line it came from, when that line is shown.
  function linkMenuRows(data) {
    const rows = transcript.querySelectorAll(".tline");
    const lines = decodedEl.querySelectorAll("tbody tr");
    (data.items || []).forEach((item, index) => {
      const tr = lines[index];
      if (!tr) return;
      const match = [];
      data.steps.forEach((step, stepIndex) => {
        if (step.direction === "server" && step.raw === item.raw + "\r\n" && rows[stepIndex]) {
          match.push(rows[stepIndex]);
        }
      });
      if (!match.length) return;
      const on = () => match.forEach((r) => r.classList.add("is-linked"));
      const off = () => match.forEach((r) => r.classList.remove("is-linked"));
      tr.addEventListener("mouseenter", on);
      tr.addEventListener("mouseleave", off);
    });
  }

  // ---- 2. break it --------------------------------------------------------

  function escapeWire(text) {
    const map = { "\\": "\\\\", "\r\n": "\\r\\n\n", "\r": "\\r", "\n": "\\n", "\t": "\\t" };
    return text.replace(/\\|\r\n|\r|\n|\t/g, (m) => map[m]);
  }

  // Real newlines in the textarea are cosmetic (they follow each \r\n); only escapes count.
  function unescapeWire(text) {
    return text
      .replace(/\r?\n/g, "")
      .replace(/\\(r|n|t|\\)/g, (_, c) => ({ r: "\r", n: "\n", t: "\t", "\\": "\\" }[c]));
  }

  function renderBreak(result) {
    breakResult.textContent = "";
    const s = result.summary;
    const line = document.createElement("p");
    line.className = "break__summary";
    line.textContent = result.unchanged
      ? "Unedited. The parser finds the same structure the recording has."
      : `Edited: ${s.byte_count} bytes, ${s.line_count} lines, ${s.item_count} menu entries, ` +
        `${s.terminated ? "ends with a period line" : "no period line at the end"}.`;
    breakResult.appendChild(line);

    const issues = result.introduced_issues || [];
    if (!result.unchanged) {
      const head = document.createElement("p");
      head.className = issues.length ? "break__bad" : "break__ok";
      head.textContent = issues.length
        ? "The edit introduced:"
        : "The edit introduced no new parser issues.";
      breakResult.appendChild(head);
    }
    if (issues.length) {
      const list = document.createElement("ul");
      list.className = "break__issues";
      issues.forEach((issue) => {
        const li = document.createElement("li");
        li.textContent = issue;
        list.appendChild(li);
      });
      breakResult.appendChild(list);
    }
    breakState.textContent = result.unchanged ? "unedited" : issues.length ? "broken" : "edited";
  }

  async function analyze() {
    if (!current) return;
    const ticket = ++sequence;
    const response = unescapeWire(breakText.value);
    try {
      const res = await fetch("/api/analyze", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...current.request, response: response }),
      });
      const body = await res.json();
      if (ticket !== sequence) return; // a newer edit superseded this one
      if (!res.ok) {
        breakResult.textContent = body.error ? body.error.message : "The parser refused the input.";
        return;
      }
      renderBreak(body);
    } catch (error) {
      breakResult.textContent = "The API did not answer.";
    }
  }

  breakText.addEventListener("input", () => {
    if (timer) clearTimeout(timer);
    timer = setTimeout(analyze, 250);
  });
  breakReset.addEventListener("click", () => {
    breakText.value = escapeWire(original);
    analyze();
  });

  // ---- 3. dossier ---------------------------------------------------------

  function setExport(request) {
    const query = new URLSearchParams({
      host: request.host,
      port: String(request.port),
      selector: request.selector,
    });
    exportMd.href = `/api/dossier?${query}&format=markdown`;
    exportJson.href = `/api/dossier?${query}&format=json`;
    exportBox.hidden = false;
  }

  // ---- wiring -------------------------------------------------------------

  document.addEventListener("hotline:clear", () => {
    current = null;
    decodeBar.hidden = true;
    hint.hidden = true;
    breakPanel.hidden = true;
    exportBox.hidden = true;
  });

  document.addEventListener("hotline:run", (event) => {
    current = event.detail;
    const data = current.data;
    decorate(data);
    linkMenuRows(data);
    setExport(current.request);

    original = data.response || "";
    if (original) {
      breakText.value = escapeWire(original);
      breakState.textContent = "unedited";
      breakResult.textContent = "";
      breakPanel.hidden = false;
    } else {
      breakPanel.hidden = true; // an error fixture has no response bytes to edit
    }
  });
})();
