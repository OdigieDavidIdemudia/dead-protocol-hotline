// Workspace run flow. Replays a fixture through /api/replay, reveals the transcript,
// and drives the score: tense while running, warm on success, dissonant when the line drops.
(function () {
  const form = document.getElementById("run-form");
  if (!form) return;

  const hostInput = document.getElementById("host");
  const portInput = document.getElementById("port");
  const selectorInput = document.getElementById("selector");
  const runButton = document.getElementById("run");
  const statusEl = document.getElementById("ws-status");
  const transcriptEl = document.getElementById("ws-transcript");
  const decodedEl = document.getElementById("ws-decoded");
  const notesEl = document.getElementById("ws-notes");
  const bytesEl = document.getElementById("ws-bytes");
  const countEl = document.getElementById("ws-count");
  const errorBox = document.getElementById("ws-error");
  const errorTitle = document.getElementById("ws-error-title");
  const errorText = document.getElementById("ws-error-text");
  const suggestEl = document.getElementById("ws-suggest");

  const sound = window.HotlineSound || null;
  const music = window.HotlineMusic || null;
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");

  let busy = false;

  const sleep = (ms) => new Promise((r) => setTimeout(r, reduced.matches ? 0 : ms));

  function clearOutput() {
    transcriptEl.textContent = "";
    decodedEl.textContent = "";
    notesEl.textContent = "";
    bytesEl.textContent = "—";
    countEl.textContent = "—";
    errorBox.hidden = true;
    document.dispatchEvent(new Event("hotline:clear"));
  }

  function wireGlyph(raw) {
    return raw
      .replace(/\r\n/g, "␍␊")
      .replace(/\n/g, "␊")
      .replace(/\r/g, "␍")
      .replace(/\t/g, "⇥");
  }

  function lineRow(step, index) {
    const row = document.createElement("div");
    row.className = `tline tline--${step.direction}${step.is_terminator ? " tline--term" : ""}`;
    row.dataset.dir = step.direction;
    row.dataset.bytes = String(step.bytes);
    row.dataset.term = String(step.is_terminator);

    const no = document.createElement("span");
    no.className = "tline__no";
    no.textContent = String(index).padStart(2, "0");

    const dir = document.createElement("span");
    dir.className = "tline__dir";
    dir.setAttribute("aria-hidden", "true");
    dir.textContent = step.direction === "client" ? "→" : step.direction === "server" ? "←" : "!";

    const raw = document.createElement("span");
    raw.className = "tline__raw";
    raw.textContent = wireGlyph(step.raw);

    row.append(no, dir, raw);
    return row;
  }

  function renderDecoded(payload) {
    const items = payload.items || [];
    if (!items.length) {
      decodedEl.innerHTML = '<p class="faint">No menu entries in this response.</p>';
      countEl.textContent = "0 items";
      return;
    }

    const table = document.createElement("table");
    table.className = "menu-table";
    const head = document.createElement("thead");
    head.innerHTML = "<tr><th scope=\"col\">Type</th><th scope=\"col\">Entry</th></tr>";
    table.appendChild(head);

    const body = document.createElement("tbody");
    items.forEach((item) => {
      const tr = document.createElement("tr");
      const typeCell = document.createElement("td");
      const badge = document.createElement("span");
      badge.className = `badge badge--${item.category}`;
      badge.textContent = `${item.type_char} · ${item.type_name}`;
      badge.title = item.standard;
      const scope = document.createElement("span");
      scope.className = "badge__scope";
      scope.textContent = item.standard === "RFC 1436" ? "RFC" : "conv";
      badge.appendChild(scope);
      typeCell.appendChild(badge);

      const entryCell = document.createElement("td");
      const display = document.createElement("span");
      display.className = "item-display";
      display.textContent = item.display;
      entryCell.appendChild(display);
      if (item.selector) {
        const sel = document.createElement("span");
        sel.className = "item-selector";
        sel.textContent = item.selector;
        entryCell.appendChild(sel);
      }
      tr.append(typeCell, entryCell);
      body.appendChild(tr);
    });
    table.appendChild(body);
    decodedEl.textContent = "";
    decodedEl.appendChild(table);
    countEl.textContent = `${items.length} items`;
  }

  function renderNotes(payload) {
    (payload.steps || []).forEach((step, index) => {
      if (!step.note) return;
      const note = document.createElement("div");
      note.className = "note";
      const key = document.createElement("span");
      key.className = "note__key";
      key.textContent = `${step.direction} ${String(index + 1).padStart(2, "0")}`;
      const text = document.createElement("span");
      text.className = "note__text";
      text.textContent = step.note;
      note.append(key, text);
      notesEl.appendChild(note);
    });
  }

  async function reveal(rows) {
    rows.forEach((row) => row.classList.add("is-hidden"));
    for (const row of rows) {
      row.classList.remove("is-hidden");
      document.dispatchEvent(
        new CustomEvent("hotline:row", { detail: { dir: row.dataset.dir, term: row.dataset.term === "true" } })
      );
      if (row.dataset.dir === "client") {
        if (sound) sound.packet();
      } else if (row.dataset.term === "true") {
        if (sound) sound.thud();
      } else if (sound) {
        sound.click();
      }
      await sleep(row.dataset.term === "true" ? 480 : 150);
    }
  }

  function glitch(node) {
    if (!node) return;
    if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    node.classList.remove("is-glitch");
    void node.offsetWidth;
    node.classList.add("is-glitch");
    window.setTimeout(() => node.classList.remove("is-glitch"), 240);
  }

  function showError(title, message, targets, statusText) {
    errorTitle.textContent = title;
    errorText.textContent = message;
    suggestEl.textContent = "";
    (targets || []).forEach((target) => {
      const button = document.createElement("button");
      button.type = "button";
      button.className = "btn btn--ghost btn--sm";
      button.textContent = `${target.host}:${target.port} ${target.selector || "(root)"}`;
      button.addEventListener("click", () => {
        hostInput.value = target.host;
        portInput.value = String(target.port);
        selectorInput.value = target.selector || "";
        hostInput.focus();
      });
      suggestEl.appendChild(button);
    });
    errorBox.hidden = false;
    document.dispatchEvent(new CustomEvent("hotline:fail", { detail: { title: title } }));
    if (sound) sound.flatline();
    statusEl.textContent =
      statusText || "The line dropped. Pick another target and run again.";
  }

  async function run() {
    if (busy) return;
    busy = true;
    runButton.disabled = true;
    runButton.textContent = "Running…";
    clearOutput();

    const payload = {
      host: hostInput.value.trim(),
      port: Number(portInput.value),
      selector: selectorInput.value,
    };

    statusEl.textContent = `Dialling ${payload.host}:${payload.port} …`;
    if (sound) {
      sound.unlock();
      sound.dial();
      if (sound.handshake) sound.handshake();
    }
    document.dispatchEvent(new CustomEvent("hotline:dial", { detail: payload }));
    if (music) music.ensureTheme();

    try {
      const response = await fetch("/api/replay", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      const data = await response.json();

      if (!response.ok) {
        showError("No such line", data.error ? data.error.message : "The bridge refused the request.", data.targets);
        return;
      }

      const steps = data.steps || [];
      const rows = steps.map((step, index) => lineRow(step, index + 1));
      transcriptEl.textContent = "";
      rows.forEach((row) => transcriptEl.appendChild(row));
      bytesEl.textContent = data.summary ? `${data.summary.byte_count} B` : "—";

      renderDecoded(data);
      renderNotes(data);
      document.dispatchEvent(new CustomEvent("hotline:run", { detail: { data: data, request: payload } }));
      await reveal(rows);

      if (data.fixture.outcome !== "ok") {
        const firstLine = String(data.response || "").split("\r\n")[0] || "";
        const type = firstLine.charAt(0);
        const hint = /\/[\w.\-\/]*\w/.exec(firstLine.slice(1));
        const status = hint
          ? "The server refused, but it left a path. Follow the hint above."
          : undefined;
        if (type === "3") {
          glitch(transcriptEl);
          showError(
            "The line is dead. It is also being polite.",
            "The server answered with a type 3. That is an error, not a crash. The quote above is the only clue.",
            [],
            status
          );
        } else if (data.fixture.outcome === "timeout") {
          showError(
            "The line went quiet.",
            "No answer. The fixture records a timeout, so the client cannot tell a slow server from a dead one.",
            [],
            status
          );
        } else {
          showError(
            "The server refused",
            data.fixture.error && data.fixture.error.message
              ? data.fixture.error.message
              : "The fixture records an error response. The transcript above is the evidence.",
            [],
            status
          );
        }
        return;
      }

      if (sound) sound.chime();
      statusEl.textContent = data.summary
        ? `Recovered: ${data.summary.item_count} entries, ${data.summary.byte_count} bytes, ${data.fixture.id}.`
        : `Replayed ${data.fixture.id}.`;
    } catch (error) {
      showError("The bridge is unreachable", "The API did not answer. Check that the server is running.", []);
    } finally {
      busy = false;
      runButton.disabled = false;
      runButton.textContent = "Run";
      document.dispatchEvent(new CustomEvent("hotline:run-done"));
    }
  }

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    run();
  });
})();
