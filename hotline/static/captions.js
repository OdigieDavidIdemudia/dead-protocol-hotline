// Captions for the workspace: what the narrator says, and a plain description of each
// sound cue, so the page works with the sound off or for someone who cannot hear it.
// Sound captions describe the sound (pitch and shape), never what it "means".
(function () {
  const box = document.getElementById("caption");
  if (!box) return;

  const SHOW_MS = 4500;
  let timer = null;

  function show(text, kind) {
    box.textContent = text;
    box.dataset.kind = kind || "say";
    box.hidden = false;
    if (timer) clearTimeout(timer);
    timer = setTimeout(() => {
      box.hidden = true;
    }, SHOW_MS);
  }

  window.HotlineCaption = { show: show };

  const sound = window.HotlineSound || null;
  if (!sound) return;

  const labels = {
    dial: "[two dial tones, then a warbling handshake]",
    thud: "[low thud]",
    chime: "[three rising notes]",
    flatline: "[one long falling tone]",
    win: "[four rising notes]",
    drop: "[two long falling tones]",
  };

  Object.keys(labels).forEach((name) => {
    const original = sound[name];
    if (typeof original !== "function") return;
    sound[name] = function () {
      if (!sound.isMuted()) show(labels[name], "sound");
      return original.apply(sound, arguments);
    };
  });
})();
