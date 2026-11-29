// The guided mission is data: the persona carries its target, optional follow-up and win rule.
// A "step" is one dial the server answered. When the target is an error with a path in its display
// field, the follow-up comes from those bytes, not from a constant in this file. No clock.
(function () {
  const panel = document.getElementById("mission");
  if (!panel) return;

  const KEY = "hotline-mission";
  const form = document.getElementById("run-form");
  const hostInput = document.getElementById("host");
  const portInput = document.getElementById("port");
  const selectorInput = document.getElementById("selector");

  const titleEl = document.getElementById("mission-title");
  const targetStep = document.getElementById("m-target-step");
  const targetSelector = document.getElementById("m-target-selector");
  const followStep = document.getElementById("m-follow-step");
  const countEl = document.getElementById("m-count");
  const resultEl = document.getElementById("m-result");
  const quoteEl = document.getElementById("m-quote");
  const dossierRow = document.getElementById("m-3");
  const dialCatalogue = document.getElementById("m-dial-catalogue");
  const dialHint = document.getElementById("m-dial-hint");
  const restart = document.getElementById("m-restart");
  const guideEl = document.getElementById("mission-guide");
  const guideText = document.getElementById("mission-guide-text");
  const guideTargets = [
    dialCatalogue,
    dialHint,
    document.getElementById("ws-export-md"),
    restart,
  ];
  const rows = {
    catalogue: document.getElementById("m-1"),
    hint: document.getElementById("m-2"),
    dossier: document.getElementById("m-3"),
  };

  const FALLBACK = {
    title: "Mission: recover the old catalogue",
    target: "/old/catalogue.txt",
    target_step: "Dial",
    target_cta: "Dial the catalogue",
    follow: "",
    follow_from_hint: true,
    follow_step: "Follow what the server tells you",
    follow_cta: "",
  };

  const store = window.HotlinePersona || null;
  const narrator = window.HotlineNarrator || null;
  const sound = window.HotlineSound || null;
  const persona = store ? store.get() : null;
  const mission = persona && persona.mission ? persona.mission : FALLBACK;
  const limit = persona ? persona.step_limit || 0 : 0;
  const needsDossier = Boolean(persona && persona.needs_dossier);
  const hasFollow = Boolean(mission.follow_from_hint || mission.follow);

  const fresh = () => ({
    version: 2,
    persona: persona ? persona.id : "",
    steps: 0,
    targetDone: false,
    hint: "",
    quote: "",
    followDone: false,
    dossier: false,
    lastSelector: null,
    over: false,
    finished: false,
  });

  function load() {
    try {
      const saved = JSON.parse(sessionStorage.getItem(KEY) || "null");
      if (saved && saved.version === 2 && saved.persona === (persona ? persona.id : "")) {
        return saved;
      }
    } catch (_) {
      /* fall through to a fresh mission */
    }
    return fresh();
  }

  let state = load();
  let running = false;
  let guideTimer = null;
  const save = () => {
    try {
      sessionStorage.setItem(KEY, JSON.stringify(state));
    } catch (_) {
      /* storage blocked: the mission just will not survive a reload */
    }
  };

  function hideGuide() {
    if (guideTimer) {
      clearTimeout(guideTimer);
      guideTimer = null;
    }
    if (guideEl) guideEl.hidden = true;
    guideTargets.forEach((el) => {
      if (el) el.classList.remove("is-guided");
    });
  }

  // The ghost is the judge's "mischief" layer: a quiet prompt, never a modal.
  // It only points at the action the current mission state already allows.
  function guideForState() {
    if (running || state.finished) return null;
    if (state.over) {
      return { el: restart, text: "The line dropped. Start again." };
    }
    if (needsDossier && state.targetDone && !state.dossier) {
      return {
        el: document.getElementById("ws-export-md"),
        text: "Write it down. Download the dossier.",
      };
    }
    if (hasFollow && state.targetDone && !state.followDone && state.hint) {
      return { el: dialHint, text: `It left a path. Dial ${state.hint}.` };
    }
    if (!state.targetDone) {
      return {
        el: dialCatalogue,
        text: `The switchboard is cold. ${mission.target_cta || "Dial it"}.`,
      };
    }
    return null;
  }

  function showGuide() {
    guideTimer = null;
    if (!guideEl || running) return;
    const step = guideForState();
    if (!step || !step.el || step.el.hidden || step.el.offsetParent === null) {
      hideGuide();
      return;
    }
    guideTargets.forEach((el) => {
      if (el) el.classList.remove("is-guided");
    });
    guideText.textContent = step.text;
    guideEl.hidden = false;
    step.el.classList.add("is-guided");
  }

  function refreshGuide() {
    hideGuide();
    if (!guideEl || running || state.finished) return;
    guideTimer = setTimeout(showGuide, 2500);
  }

  function say(text) {
    // The caption is shown whether or not the narrator speaks.
    if (window.HotlineCaption) window.HotlineCaption.show(text, "say");
    if (!persona || !narrator || !narrator.isEnabled()) return;
    narrator.narrate(text, persona.pitch);
  }

  // First "/path" in the error display field that is not the selector we asked for.
  function hintFrom(response, asked) {
    const line = (response || "").split("\r\n")[0] || "";
    const text = line.slice(1).split("\t")[0];
    const found = text.match(/\/[\w.\-\/]*\w/g) || [];
    const target = found.find((path) => path !== asked);
    return { quote: text, hint: target || "" };
  }

  function mark(row, done) {
    row.classList.toggle("is-done", done);
  }

  function render() {
    panel.hidden = false;
    titleEl.textContent = mission.title;
    targetStep.textContent = mission.target_step || "Dial";
    targetSelector.textContent = mission.target;
    followStep.textContent = mission.follow_step || "Follow what the server tells you";

    countEl.textContent = limit ? `Steps ${state.steps} / ${limit}` : `Steps ${state.steps}`;
    mark(rows.catalogue, state.targetDone);
    mark(rows.hint, state.followDone);
    dossierRow.hidden = !needsDossier;
    mark(rows.dossier, state.dossier);

    quoteEl.hidden = !state.quote;
    quoteEl.textContent = state.quote ? `The server said: \u201c${state.quote}\u201d` : "";

    dialCatalogue.textContent = mission.target_cta || "Dial it";
    dialCatalogue.hidden = state.targetDone;
    dialCatalogue.disabled = running;

    const followVisible =
      hasFollow && !state.followDone && (!mission.follow_from_hint || Boolean(state.hint));
    rows.hint.hidden = !followVisible;
    dialHint.hidden = !followVisible;
    dialHint.disabled = running;
    if (hasFollow) {
      dialHint.textContent = mission.follow_from_hint
        ? state.hint
          ? `Dial ${state.hint}`
          : ""
        : mission.follow_cta || `Dial ${mission.follow}`;
    }

    if (state.finished) {
      resultEl.className = "mission__result mission__result--win";
      resultEl.textContent = `Recovered in ${state.steps} step${state.steps === 1 ? "" : "s"}.`;
    } else if (state.over) {
      resultEl.className = "mission__result mission__result--lose";
      resultEl.textContent = `The line dropped: ${state.steps} steps used, ${limit} allowed. Restart to try again.`;
    } else if (state.targetDone && needsDossier && !state.dossier) {
      resultEl.className = "mission__result";
      resultEl.textContent =
        "Recovered. Now download the dossier for this exchange: the record needs its provenance.";
    } else {
      resultEl.className = "mission__result";
      resultEl.textContent = "";
    }
    refreshGuide();
  }

  function check() {
    const done =
      state.targetDone && (!hasFollow || state.followDone) && (!needsDossier || state.dossier);
    if (done && !state.finished && !state.over) {
      state.finished = true;
      if (sound && sound.win) sound.win();
      say("Recovered. Write it down.");
    } else if (!done && limit && state.steps >= limit && !state.finished && !state.over) {
      const missionDialed = state.targetDone && (!hasFollow || state.followDone);
      // The dossier step does not cost a step, so a missing dossier is not a loss.
      if (!missionDialed) {
        state.over = true;
        if (sound && sound.drop) sound.drop();
        say("The line dropped.");
      }
    }
  }

  function dial(selector) {
    if (running) return;
    running = true;
    hideGuide();
    dialCatalogue.disabled = true;
    dialHint.disabled = true;
    hostInput.value = "gopher";
    portInput.value = "70";
    selectorInput.value = selector;
    // Dispatch the submit event directly: the form lives inside a closed <details>,
    // and a fast click can otherwise land while the previous reveal is still busy.
    form.dispatchEvent(new Event("submit", { cancelable: true, bubbles: true }));
  }

  document.addEventListener("hotline:run-done", () => {
    running = false;
    render();
  });

  document.addEventListener("hotline:run", (event) => {
    const { data, request } = event.detail;
    state.lastSelector = request.selector;
    if (state.finished || state.over) {
      save();
      return;
    }
    state.steps += 1;

    const followSelector = mission.follow || state.hint;
    if (request.selector === mission.target) {
      if (mission.follow_from_hint && data.fixture.outcome === "error") {
        const lifted = hintFrom(data.response, mission.target);
        state.targetDone = true;
        state.quote = lifted.quote;
        state.hint = lifted.hint;
        say("Type three. The server refuses, politely.");
      } else if (data.fixture.outcome === "ok") {
        state.targetDone = true;
        say("The target answered.");
      }
    } else if (
      hasFollow &&
      followSelector &&
      request.selector === followSelector &&
      data.fixture.outcome === "ok"
    ) {
      state.followDone = true;
    }
    check();
    save();
    render();
  });

  // The dossier is a real download of the real exchange, so clicking it counts for the Archivist.
  // Only the recovered exchange counts, not a random dial.
  ["ws-export-md", "ws-export-json"].forEach((id) => {
    const link = document.getElementById(id);
    if (!link) return;
    link.addEventListener("click", () => {
      const recoveredSelector = hasFollow ? mission.follow || state.hint : mission.target;
      const eligible =
        state.targetDone &&
        (!hasFollow || state.followDone) &&
        state.lastSelector === recoveredSelector;
      if (!eligible || state.dossier) return;
      state.dossier = true;
      check();
      save();
      render();
    });
  });

  dialCatalogue.addEventListener("click", () => dial(mission.target));
  dialHint.addEventListener("click", () => {
    const follow = mission.follow || state.hint;
    if (follow) dial(follow);
  });
  restart.addEventListener("click", () => {
    state = fresh();
    save();
    render();
  });

  // A click or a keyboard focus means the operator is already moving: get out of the way.
  panel.addEventListener("pointerdown", hideGuide);
  panel.addEventListener("focusin", hideGuide);

  render();
})();
