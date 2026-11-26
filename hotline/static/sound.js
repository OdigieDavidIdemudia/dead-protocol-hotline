// Synthesized arcade audio. No files, no CDN, no licensing questions.
// Every sound is built from oscillators and a noise buffer at call time.
(function () {
  const KEY = "hotline-sound";
  let ctx = null;
  let master = null;
  let muted = localStorage.getItem(KEY) === "off";

  function ensure() {
    if (muted) return null;
    if (!ctx) {
      const Ctor = window.AudioContext || window.webkitAudioContext;
      if (!Ctor) return null;
      ctx = new Ctor();
      master = ctx.createGain();
      master.gain.value = 0.6;
      master.connect(ctx.destination);
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  function tone(opts) {
    const c = ensure();
    if (!c) return;
    const freq = opts.freq || 440;
    const dur = opts.dur || 0.1;
    const type = opts.type || "square";
    const peak = opts.gain || 0.08;
    const t = c.currentTime + (opts.delay || 0);

    const osc = c.createOscillator();
    const gain = c.createGain();
    osc.type = type;
    osc.frequency.setValueAtTime(freq, t);
    if (opts.to) osc.frequency.exponentialRampToValueAtTime(Math.max(opts.to, 1), t + dur);

    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(peak, t + 0.008);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + dur);

    osc.connect(gain);
    gain.connect(master);
    osc.start(t);
    osc.stop(t + dur + 0.02);
  }

  function noise(dur, peak) {
    const c = ensure();
    if (!c) return;
    const frames = Math.max(1, Math.floor(c.sampleRate * (dur || 0.03)));
    const buffer = c.createBuffer(1, frames, c.sampleRate);
    const data = buffer.getChannelData(0);
    for (let i = 0; i < frames; i += 1) data[i] = (Math.random() * 2 - 1) * 0.6;

    const src = c.createBufferSource();
    const gain = c.createGain();
    const filter = c.createBiquadFilter();
    filter.type = "highpass";
    filter.frequency.value = 900;

    gain.gain.setValueAtTime(peak || 0.05, c.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.0001, c.currentTime + (dur || 0.03));

    src.buffer = buffer;
    src.connect(filter);
    filter.connect(gain);
    gain.connect(master);
    src.start();
  }

  const api = {
    unlock: ensure,
    isMuted: () => muted,
    setMuted: (value) => {
      muted = Boolean(value);
      localStorage.setItem(KEY, muted ? "off" : "on");
      paint();
      if (!muted) tone({ freq: 660, dur: 0.06, gain: 0.05 });
    },
    dial() {
      tone({ freq: 350, dur: 0.12, gain: 0.06 });
      tone({ freq: 440, dur: 0.12, gain: 0.06, delay: 0.14 });
    },
    packet() {
      tone({ freq: 880, to: 1320, dur: 0.05, gain: 0.035 });
    },
    click() {
      noise(0.014, 0.035);
    },
    thud() {
      tone({ freq: 150, to: 55, dur: 0.22, type: "triangle", gain: 0.16 });
      noise(0.05, 0.03);
    },
    chime() {
      [523.25, 659.25, 783.99].forEach((f, i) =>
        tone({ freq: f, dur: 0.16, gain: 0.055, delay: i * 0.09 })
      );
    },
    flatline() {
      tone({ freq: 220, to: 96, dur: 0.9, type: "sawtooth", gain: 0.07 });
    },
    handshake() {
      for (let i = 0; i < 6; i += 1) {
        tone({ freq: i % 2 ? 2100 : 1300, dur: 0.05, gain: 0.03, delay: 0.3 + i * 0.06 });
      }
    },
    win() {
      [392, 523.25, 659.25, 783.99].forEach((f, i) =>
        tone({ freq: f, dur: 0.2, gain: 0.06, delay: i * 0.12 })
      );
    },
    drop() {
      tone({ freq: 196, to: 70, dur: 1.2, type: "sawtooth", gain: 0.08 });
      tone({ freq: 98, to: 49, dur: 1.4, type: "triangle", gain: 0.07, delay: 0.1 });
    },
  };

  const button = document.getElementById("sound-toggle");
  const label = document.getElementById("sound-label");

  function paint() {
    if (!button) return;
    button.setAttribute("aria-pressed", String(!muted));
    button.textContent = muted ? "Sound off" : "Sound on";
    if (label) label.textContent = muted ? "Sound off" : "Sound on";
  }

  if (button) {
    button.addEventListener("click", () => api.setMuted(!muted));
  }

  paint();
  window.HotlineSound = api;
})();
