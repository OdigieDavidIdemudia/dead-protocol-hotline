// The exchange player: reveals the transcript line by line, drives the circuit,
// and calls the sound engine. Progressive enhancement — without JS every line
// is already on screen.
(function () {
  const button = document.getElementById("play-sample");
  const stage = document.getElementById("stage");
  const status = document.getElementById("stage-status");
  const lines = Array.from(document.querySelectorAll(".tline"));
  if (!button || !stage || !lines.length) return;

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const wait = (ms) => new Promise((resolve) => setTimeout(resolve, reduced.matches ? 0 : ms));
  const sound = window.HotlineSound;
  const music = window.HotlineMusic || null;
  let running = false;

  async function play() {
    if (running) return;
    running = true;
    button.disabled = true;
    button.textContent = "Playing…";

    if (sound) sound.unlock();
    if (sound) sound.dial();
    if (music) music.duck();

    stage.classList.add("is-live");
    lines.forEach((line) => line.classList.add("is-hidden"));
    if (status) status.textContent = "Dialling gopher:70 — an empty selector asks for the root menu.";

    await wait(360);

    for (const line of lines) {
      line.classList.remove("is-hidden");
      const direction = line.dataset.dir;
      const terminator = line.dataset.term === "true";

      if (direction === "client") {
        if (sound) sound.packet();
        if (status) status.textContent = "Request sent: two bytes of CRLF, and nothing else.";
      } else if (terminator) {
        if (sound) sound.thud();
        if (status) status.textContent =
          "Terminator: a line containing only a period. It ends the item, not the connection.";
      } else {
        if (sound) sound.click();
        if (status) status.textContent = `Server sent ${line.dataset.bytes} bytes.`;
      }

      await wait(terminator ? 620 : 200);
    }

    if (sound) sound.chime();
    if (status) {
      const count = button.dataset.count || "5";
      const bytes = button.dataset.bytes || "412";
      status.textContent = `Complete: ${count} entries and ${bytes} bytes, every one of them explained.`;
    }
    stage.classList.remove("is-live");
    button.disabled = false;
    button.textContent = "Replay exchange";
    if (music) music.unduck();
    running = false;
  }

  button.addEventListener("click", play);
})();
