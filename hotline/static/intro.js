// Cold open playback. Local prototype: five authored lines per persona,
// one typewriter, one bat, no dependencies.
(function () {
  const dataEl = document.getElementById("persona-data");
  if (!dataEl) return;

  const personas = JSON.parse(dataEl.textContent);
  const byId = new Map(personas.map((p) => [p.id, p]));

  const pick = document.getElementById("pick");
  const scene = document.getElementById("scene");
  const linesEl = document.getElementById("lines");
  const whoEl = document.getElementById("scene-who");
  const statEl = document.getElementById("scene-stat");
  const hostEl = document.getElementById("scene-host");
  const meterEl = document.getElementById("meter");
  const hintEl = document.getElementById("hint");
  const bat = document.getElementById("bat");
  const enter = document.getElementById("enter");
  const skipBtn = document.getElementById("skip");
  const replayBtn = document.getElementById("replay");
  const repickBtn = document.getElementById("repick");

  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
  const sound = window.HotlineSound || null;
  const narrator = window.HotlineNarrator || null;
  const music = window.HotlineMusic || null;

  let clip = null;

  function stopClip() {
    const audio = clip;
    if (!audio) return;
    clip = null;
    try {
      audio.pause();
      audio.currentTime = 0;
    } catch (_) {
      /* ignore */
    }
    if (audio._hotlineFinish) audio._hotlineFinish();
  }

  function playClip(url) {
    return new Promise((resolve) => {
      let done = false;
      const finish = () => {
        if (done) return;
        done = true;
        clip = null;
        document.dispatchEvent(new CustomEvent("hotline:narrate-end"));
        resolve();
      };
      document.dispatchEvent(new CustomEvent("hotline:narrate-start"));
      try {
        const audio = new Audio(url);
        audio._hotlineFinish = finish;
        clip = audio;
        audio.volume = 1;
        audio.onended = finish;
        audio.onerror = finish;
        const started = audio.play();
        if (started && started.catch) started.catch(finish);
        window.setTimeout(finish, 15000);
      } catch (_) {
        finish();
      }
    });
  }

  let current = personas[0];
  let run = 0; // cancels in-flight typing on skip / replay / repick
  let playing = false;

  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

  function setPersona(persona) {
    current = persona;
    document.querySelector(".scene").style.setProperty("--accent-scene", persona.accent);
    whoEl.textContent = persona.name;
    statEl.textContent = `${persona.stat} · ${persona.stat_value}`;
    hintEl.textContent = persona.tagline;
  }

  function resetScene() {
    linesEl.innerHTML = "";
    meterEl.style.width = "0%";
    bat.classList.remove("is-flying");
    enter.setAttribute("aria-disabled", "true");
  }

  async function typeLine(text, token) {
    const span = document.createElement("span");
    span.className = "crt__line crt__line--new";
    const caret = document.createElement("span");
    caret.className = "crt__caret";
    span.appendChild(caret);
    linesEl.appendChild(span);

    if (reduced.matches) {
      span.textContent = text;
      return;
    }

    let buffer = "";
    for (let i = 0; i < text.length; i += 1) {
      if (token !== run) return;
      buffer += text[i];
      span.textContent = buffer;
      span.appendChild(caret);
      if (sound && i % 4 === 0) sound.click();
      await sleep(text[i] === " " ? 26 : 15);
    }
    span.textContent = text;
    if (sound) sound.click();
  }

  async function play() {
    run += 1;
    const token = run;
    playing = true;
    skipBtn.hidden = false;
    resetScene();
    setPersona(current);
    hintEl.textContent = current.tagline;

    if (sound) {
      sound.unlock();
      sound.dial();
    }

    await sleep(reduced.matches ? 0 : 420);
    if (token !== run) return;

    for (let i = 0; i < current.lines.length; i += 1) {
      if (token !== run) return;
      await typeLine(current.lines[i], token);
      if (token !== run) return;
      meterEl.style.width = `${Math.round(((i + 1) / current.lines.length) * 100)}%`;

      if (i === 1 && !reduced.matches) {
        bat.classList.add("is-flying");
      }

      // Recorded narration wins; browser TTS is the fallback; silence last.
      const narratorOn = narrator ? narrator.isEnabled() : false;
      const clipUrl = current.audio && current.audio[i];
      if (narratorOn && clipUrl) {
        await playClip(clipUrl);
      } else if (narratorOn && !reduced.matches) {
        await narrator.narrate(current.lines[i], current.pitch);
      } else {
        await sleep(reduced.matches ? 0 : 420);
      }
      if (token !== run) return;
      await sleep(160);
    }

    if (token !== run) return;
    if (sound) sound.chime();
    hintEl.textContent = "The line is open. You have the selector.";
    enter.removeAttribute("aria-disabled");
    skipBtn.hidden = true;
    playing = false;
  }

  function finishInstantly() {
    run += 1;
    playing = false;
    skipBtn.hidden = true;
    if (narrator) narrator.stop();
    stopClip();
    linesEl.innerHTML = "";
    current.lines.forEach((text) => {
      const span = document.createElement("span");
      span.className = "crt__line";
      span.textContent = text;
      linesEl.appendChild(span);
    });
    meterEl.style.width = "100%";
    bat.classList.remove("is-flying");
    hintEl.textContent = "Skipped. The line is open.";
    enter.removeAttribute("aria-disabled");
    if (sound) sound.chime();
  }

  function openScene(persona) {
    current = persona;
    if (window.HotlinePersona) window.HotlinePersona.set(persona.id);
    pick.hidden = true;
    scene.hidden = false;
    setPersona(persona);
    hostEl.textContent = "gopher:70";
    window.scrollTo(0, 0);
    if (music) music.start(persona.id);
    play();
  }

  function backToPick() {
    run += 1;
    playing = false;
    scene.hidden = true;
    pick.hidden = false;
    if (narrator) narrator.stop();
    stopClip();
    if (music) music.setPersona("speedrunner");
    resetScene();
  }

  document.querySelectorAll(".persona").forEach((button) => {
    button.addEventListener("click", () => {
      const persona = byId.get(button.dataset.persona);
      if (persona) openScene(persona);
    });
  });

  // Returning visitors: offer to continue instead of repeating the picker.
  const welcome = document.getElementById("welcome");
  const welcomeText = document.getElementById("welcome-text");
  const store = window.HotlinePersona || null;
  const params = new URLSearchParams(window.location.search);

  if (store && params.has("reset")) {
    store.clear();
    window.history.replaceState(null, "", "/intro");
  }

  const remembered = store ? store.get() : null;
  if (remembered && welcome) {
    welcomeText.textContent = `Welcome back. You are on shift as ${remembered.name}.`;
    welcome.hidden = false;
    document.getElementById("welcome-replay").addEventListener("click", () => {
      const persona = byId.get(remembered.id);
      if (persona) openScene(persona);
    });
    document.getElementById("welcome-reset").addEventListener("click", () => {
      store.clear();
      welcome.hidden = true;
    });
  }

  // ?persona=<id> jumps straight into that persona's scene (handy for testing and recording).
  const requested = params.get("persona");
  if (requested && byId.has(requested)) openScene(byId.get(requested));

  skipBtn.addEventListener("click", finishInstantly);
  replayBtn.addEventListener("click", () => {
    if (playing) return;
    play();
  });
  repickBtn.addEventListener("click", backToPick);

  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      if (!scene.hidden && playing) finishInstantly();
    }
  });
})();
