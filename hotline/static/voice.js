// Narrator: the browser's own speech engine. No files, no API key, no CDN.
// Voice quality depends on the machine, so it is always optional and skippable.
(function () {
  const KEY = "hotline-narrator";
  const synth = window.speechSynthesis || null;
  let enabled = localStorage.getItem(KEY) !== "off";
  let chosen = null;
  let speaking = false;
  let speechToken = 0;

  function signal(kind) {
    document.dispatchEvent(new CustomEvent(kind));
  }

  function endSpeech(token) {
    if (token !== undefined && token !== speechToken) return;
    if (!speaking) return;
    speaking = false;
    signal("hotline:narrate-end");
  }

  function pickVoice() {
    if (!synth) return null;
    const voices = synth.getVoices ? synth.getVoices() : [];
    if (!voices.length) return null;
    return (
      voices.find((v) => /Google UK English Male|Daniel|Arthur|Microsoft (Guy|David|George)/i.test(v.name)) ||
      voices.find((v) => /^en[-_]GB/i.test(v.lang)) ||
      voices.find((v) => /^en/i.test(v.lang)) ||
      voices[0] ||
      null
    );
  }

  if (synth && "onvoiceschanged" in synth) {
    synth.onvoiceschanged = () => {
      chosen = pickVoice();
    };
  }

  function stop() {
    speechToken += 1;
    if (synth) {
      try {
        synth.cancel();
      } catch (_) {
        /* ignore */
      }
    }
    endSpeech();
  }

  // Resolves when the line has been spoken (or immediately when disabled).
  function narrate(text, pitch) {
    if (!enabled || !synth) return Promise.resolve(false);
    stop();
    const token = ++speechToken;
    speaking = true;
    signal("hotline:narrate-start");
    return new Promise((resolve) => {
      let done = false;
      const finish = () => {
        if (done) return;
        done = true;
        if (token === speechToken) endSpeech(token);
        resolve(true);
      };
      try {
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 0.92;
        utterance.pitch = typeof pitch === "number" ? pitch : 0.8;
        utterance.volume = 0.95;
        if (!chosen) chosen = pickVoice();
        if (chosen) utterance.voice = chosen;
        utterance.onend = finish;
        utterance.onerror = finish;
        // Fallback: speech engines can silently fail to fire onend.
        const fallback = 500 + text.split(/\s+/).length * 300;
        window.setTimeout(finish, fallback);
        synth.speak(utterance);
      } catch (_) {
        finish();
      }
    });
  }

  const button = document.getElementById("narrator-toggle");

  function paint() {
    if (!button) return;
    button.setAttribute("aria-pressed", String(enabled));
    button.textContent = enabled ? "Narrator on" : "Narrator off";
  }

  if (button) {
    button.addEventListener("click", () => {
      enabled = !enabled;
      localStorage.setItem(KEY, enabled ? "on" : "off");
      if (!enabled) stop();
      paint();
      if (enabled) narrate("Narrator on.", 0.7);
    });
  }

  paint();
  window.HotlineNarrator = {
    narrate,
    stop,
    isEnabled: () => enabled,
    setEnabled: (value) => {
      enabled = Boolean(value);
      localStorage.setItem(KEY, enabled ? "on" : "off");
      if (!enabled) stop();
      paint();
    },
  };
})();
