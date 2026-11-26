// Background score for the four operators. The score is synthesized at runtime; the Suno
// files were removed from the submission because the account is on the free, non-commercial
// tier. The synth profiles below are the only score that ships.
// The audio element path remains for a future licensed track, but no track is configured.
(function () {
  const KEY = "hotline-music";
  let enabled = localStorage.getItem(KEY) !== "off";

  let ctx = null;
  let master = null;
  let layers = [];
  let stepTimer = null;
  let step = 0;
  let running = false;
  let currentId = "menu";

  // No file tracks ship. The synth profiles below are the score.
  const TRACKS = {};

  const MUSIC_LEVEL = 0.22;
  const DUCK_LEVEL = 0.075;
  const DUCK_HZ = 760;
  const OPEN_HZ = 18000;
  const POS_KEY = "hotline-track-positions";

  let audioEl = null;
  let audioTrack = null;
  let audioFade = null;
  let audioCtx = null;
  let audioSource = null;
  let audioFilter = null;
  let audioGain = null;
  let usingGraph = false;
  let speechDepth = 0;
  let stopTimer = null;
  let switchTimer = null;
  let switchToken = 0;
  let lastPositionSave = 0;
  let unlockArmed = false;
  let blocked = false;

  // Each profile is a small arrangement: drone, melody, rhythm, texture.
  const PROFILES = {
    menu: {
      label: "The Switchboard",
      stepMs: 620,
      root: 55,
      drone: [1, 1.5],
      arp: [0, 7, 3, 10, 7, 3],
      arpType: "triangle",
      arpGain: 0.05,
      arpDur: 1.4,
      filter: 700,
    },
    operator: {
      label: "Night Operator",
      stepMs: 880,
      root: 55,
      drone: [1, 1.498],
      arp: [0, 7, 3, 0, 10],
      arpType: "sine",
      arpGain: 0.06,
      arpDur: 2.2,
      filter: 520,
      wind: 0.22,
    },
    archivist: {
      label: "The Archive",
      stepMs: 360,
      root: 220,
      drone: [0.5, 0.75],
      arp: [0, 12, 7, 16, 12, 7, 3, 12],
      arpType: "sine",
      arpGain: 0.035,
      arpDur: 1.1,
      filter: 1800,
      hiss: 0.08,
    },
    exorcist: {
      label: "The Possession",
      stepMs: 520,
      root: 41.2,
      drone: [1, 1.414],
      arp: [0, 6, 0, 6],
      arpType: "triangle",
      arpGain: 0.04,
      arpDur: 2.6,
      filter: 300,
      heart: true,
      wind: 0.26,
    },
    workspace: {
      label: "The Run",
      stepMs: 700,
      root: 49,
      drone: [1, 1.5],
      arp: [0, 7, 6, 3],
      arpType: "triangle",
      arpGain: 0.035,
      arpDur: 1.6,
      filter: 420,
      wind: 0.12,
    },
    success: {
      label: "Recovered",
      stepMs: 420,
      root: 131,
      drone: [1, 1.5],
      arp: [0, 4, 7, 12],
      arpType: "triangle",
      arpGain: 0.05,
      arpDur: 1.2,
      filter: 1600,
    },
    error: {
      label: "Line Dropped",
      stepMs: 1000,
      root: 41.2,
      drone: [1, 1.06],
      arp: [0, 1, 0, 1],
      arpType: "triangle",
      arpGain: 0.045,
      arpDur: 1.8,
      filter: 260,
    },
    speedrunner: {
      label: "Any%",
      stepMs: 165,
      root: 110,
      drone: [1],
      arp: [0, 7, 12, 7, 3, 10, 12, 15],
      arpType: "square",
      arpGain: 0.028,
      arpDur: 0.16,
      filter: 2400,
      bass: -12,
      bassGain: 0.05,
      hat: true,
    },
  };

  function ensureAudio() {
    if (audioEl) return audioEl;
    audioEl = new Audio();
    audioEl.loop = true;
    audioEl.preload = "auto";
    audioEl.volume = 0;
    audioEl.addEventListener("error", () => {
      const failed = audioTrack;
      audioTrack = null;
      if (failed && PROFILES[failed]) startSynth(failed);
      else startSynth("menu");
    });
    audioEl.addEventListener("timeupdate", () => {
      const now = Date.now();
      if (now - lastPositionSave < 1500) return;
      lastPositionSave = now;
      savePositions();
    });
    return audioEl;
  }

  // Route the element through a low-pass and a gain so speech can pull the music
  // back without killing it: quieter, darker, then opening up again.
  function ensureGraph() {
    if (usingGraph) return true;
    if (!audioEl) return false;
    // Do not create a suspended AudioContext on the blocked autoplay attempt; wait for
    // the first real gesture, then build the graph and resume it.
    if (navigator.userActivation && navigator.userActivation.hasBeenActive === false) {
      return false;
    }
    const Ctor = window.AudioContext || window.webkitAudioContext;
    if (!Ctor) return false;
    try {
      audioCtx = audioCtx || new Ctor();
      audioSource = audioCtx.createMediaElementSource(audioEl);
      audioFilter = audioCtx.createBiquadFilter();
      audioFilter.type = "lowpass";
      audioFilter.frequency.value = OPEN_HZ;
      audioFilter.Q.value = 0.6;
      audioGain = audioCtx.createGain();
      audioGain.gain.value = 0;
      audioSource.connect(audioFilter);
      audioFilter.connect(audioGain);
      audioGain.connect(audioCtx.destination);
      if (audioFade) {
        window.clearInterval(audioFade);
        audioFade = null;
      }
      audioEl.volume = 1;
      usingGraph = true;
      return true;
    } catch (_) {
      usingGraph = false;
      return false;
    }
  }

  function fadeElement(target, ms) {
    const el = ensureAudio();
    if (audioFade) {
      window.clearInterval(audioFade);
      audioFade = null;
    }
    const from = el.volume;
    const steps = Math.max(1, Math.round(ms / 30));
    let step = 0;
    audioFade = window.setInterval(() => {
      step += 1;
      const t = step / steps;
      el.volume = Math.max(0, Math.min(1, from + (target - from) * t));
      if (step >= steps) {
        window.clearInterval(audioFade);
        audioFade = null;
      }
    }, 30);
  }

  function setMusicGain(target, seconds) {
    if (usingGraph && audioCtx && audioGain) {
      const now = audioCtx.currentTime;
      const level = Math.max(0.0001, Math.min(1, target));
      audioGain.gain.cancelScheduledValues(now);
      audioGain.gain.setValueAtTime(Math.max(0.0001, audioGain.gain.value), now);
      audioGain.gain.linearRampToValueAtTime(level, now + Math.max(0.01, seconds));
    } else if (audioEl) {
      fadeElement(target, seconds * 1000);
    }
  }

  function setFilter(hz, seconds) {
    if (!usingGraph || !audioCtx || !audioFilter) return;
    const now = audioCtx.currentTime;
    const cutoff = Math.max(120, Math.min(OPEN_HZ, hz));
    audioFilter.frequency.cancelScheduledValues(now);
    audioFilter.frequency.setValueAtTime(audioFilter.frequency.value, now);
    audioFilter.frequency.exponentialRampToValueAtTime(cutoff, now + Math.max(0.02, seconds));
  }

  function setDucked(active) {
    setMusicGain(active ? DUCK_LEVEL : MUSIC_LEVEL, active ? 0.18 : 1.15);
    setFilter(active ? DUCK_HZ : OPEN_HZ, active ? 0.12 : 1.0);
    if (master && ctx) {
      const now = ctx.currentTime;
      const level = active ? 0.32 : 0.9;
      master.gain.cancelScheduledValues(now);
      master.gain.setTargetAtTime(level, now, active ? 0.12 : 0.4);
    }
  }

  function speechStart() {
    speechDepth += 1;
    if (speechDepth === 1) setDucked(true);
  }

  function speechEnd() {
    speechDepth = Math.max(0, speechDepth - 1);
    if (!speechDepth) setDucked(false);
  }

  function savePositions() {
    if (!audioEl || !audioTrack) return;
    try {
      const raw = JSON.parse(sessionStorage.getItem(POS_KEY) || "{}");
      raw[audioTrack] = audioEl.currentTime;
      sessionStorage.setItem(POS_KEY, JSON.stringify(raw));
    } catch (_) {
      /* storage blocked */
    }
  }

  function savedPosition(id) {
    try {
      const raw = JSON.parse(sessionStorage.getItem(POS_KEY) || "{}");
      const value = raw[id];
      return typeof value === "number" && value > 1 ? value : 0;
    } catch (_) {
      return 0;
    }
  }

  function stopAudio() {
    if (!audioEl) return;
    if (audioFade) {
      window.clearInterval(audioFade);
      audioFade = null;
    }
    try {
      audioEl.pause();
      audioEl.currentTime = 0;
    } catch (_) {
      /* ignore */
    }
    if (usingGraph) setMusicGain(0, 0.01);
    else audioEl.volume = 0;
    audioTrack = null;
  }

  // Browsers block audio before a gesture. Keep one listener; the first click or key
  // anywhere starts the theme and then removes itself.
  function armUnlock() {
    if (unlockArmed) return;
    unlockArmed = true;
    const unlock = (event) => {
      const target = event && event.target;
      // The music button and persona modules handle their own click.
      if (target && target.closest && target.closest("#music-toggle, .persona, .persona__theme, .ws-theme")) {
        return;
      }
      document.removeEventListener("pointerdown", unlock, true);
      document.removeEventListener("keydown", unlock, true);
      document.removeEventListener("touchstart", unlock, true);
      unlockArmed = false;
      if (enabled) ensureTheme();
    };
    document.addEventListener("pointerdown", unlock, true);
    document.addEventListener("keydown", unlock, true);
    document.addEventListener("touchstart", unlock, true);
  }

  function themeId() {
    const store = window.HotlinePersona;
    const persona = store && store.get ? store.get() : null;
    if (persona && TRACKS[persona.id]) return persona.id;
    return "speedrunner";
  }

  function playTrack(id) {
    const track = TRACKS[id];
    if (!track) {
      startSynth(id);
      return;
    }
    if (!enabled) return;

    const el = ensureAudio();
    ensureGraph();
    if (audioCtx && audioCtx.state === "suspended") audioCtx.resume();

    if (fadeTimer) {
      window.clearTimeout(fadeTimer);
      fadeTimer = null;
    }
    if (stopTimer) {
      window.clearTimeout(stopTimer);
      stopTimer = null;
    }
    if (switchTimer) {
      window.clearTimeout(switchTimer);
      switchTimer = null;
    }

    teardown();
    currentId = id;
    paint();

    if (audioTrack === id && !el.paused) {
      setMusicGain(speechDepth ? DUCK_LEVEL : MUSIC_LEVEL, 0.25);
      setFilter(speechDepth ? DUCK_HZ : OPEN_HZ, 0.25);
      return;
    }

    const token = ++switchToken;
    const swap = () => {
      if (token !== switchToken) return;

      if (audioTrack !== id) {
        savePositions();
        audioTrack = id;
        el.src = track.file;
        try {
          el.load();
        } catch (_) {
          /* ignore */
        }
        const position = savedPosition(id);
        if (position > 1) {
          const seek = () => {
            try {
              if (position < (el.duration || Infinity) - 2) el.currentTime = position;
            } catch (_) {
              /* ignore */
            }
          };
          if (el.readyState >= 1) seek();
          else el.addEventListener("loadedmetadata", seek, { once: true });
        }
      }

      setMusicGain(0, 0.01);
      const started = el.play();
      if (started && started.then) {
        started
          .then(() => {
            blocked = false;
            paint();
          })
          .catch(() => {
            blocked = true;
            paint();
            armUnlock();
          });
      }
      setMusicGain(speechDepth ? DUCK_LEVEL : MUSIC_LEVEL, 1.1);
      setFilter(speechDepth ? DUCK_HZ : OPEN_HZ, 0.8);
    };

    if (audioTrack && audioTrack !== id && !el.paused) {
      // Let the outgoing theme fall away before the new one arrives.
      setMusicGain(0, 0.22);
      switchTimer = window.setTimeout(swap, 240);
    } else {
      swap();
    }
  }

  function ensureTheme() {
    if (!enabled) return;
    const id = themeId();
    if (TRACKS[id] && currentId === id && audioEl && !audioEl.paused) return;
    start(id);
  }

  document.addEventListener("hotline:narrate-start", speechStart);
  document.addEventListener("hotline:narrate-end", speechEnd);
  window.addEventListener("pagehide", savePositions);

  function ensureContext() {
    if (!ctx) {
      const Ctor = window.AudioContext || window.webkitAudioContext;
      if (!Ctor) return null;
      ctx = new Ctor();
    }
    if (ctx.state === "suspended") ctx.resume();
    return ctx;
  }

  function noiseBuffer(seconds) {
    const buffer = ctx.createBuffer(1, ctx.sampleRate * seconds, ctx.sampleRate);
    const data = buffer.getChannelData(0);
    let last = 0;
    for (let i = 0; i < data.length; i += 1) {
      const white = Math.random() * 2 - 1;
      last = (last + 0.02 * white) / 1.02;
      data[i] = last * 3.4;
    }
    return buffer;
  }

  function playNote(freq, when, dur, type, peak, filterHz) {
    const osc = ctx.createOscillator();
    const gain = ctx.createGain();
    const filter = ctx.createBiquadFilter();
    filter.type = "lowpass";
    filter.frequency.value = filterHz;

    osc.type = type;
    osc.frequency.setValueAtTime(freq, when);
    gain.gain.setValueAtTime(0.0001, when);
    gain.gain.exponentialRampToValueAtTime(peak, when + 0.015);
    gain.gain.exponentialRampToValueAtTime(0.0001, when + dur);

    osc.connect(filter);
    filter.connect(gain);
    gain.connect(master);
    osc.start(when);
    osc.stop(when + dur + 0.05);
  }

  function hat(when) {
    const src = ctx.createBufferSource();
    const gain = ctx.createGain();
    const filter = ctx.createBiquadFilter();
    filter.type = "highpass";
    filter.frequency.value = 5200;
    src.buffer = noiseBuffer(0.06);
    gain.gain.setValueAtTime(0.03, when);
    gain.gain.exponentialRampToValueAtTime(0.0001, when + 0.05);
    src.connect(filter);
    filter.connect(gain);
    gain.connect(master);
    src.start(when);
  }

  function heartbeat(when) {
    [0, 0.17].forEach((offset, index) => {
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();
      osc.type = "sine";
      osc.frequency.setValueAtTime(72, when + offset);
      osc.frequency.exponentialRampToValueAtTime(38, when + offset + 0.18);
      gain.gain.setValueAtTime(0.0001, when + offset);
      gain.gain.exponentialRampToValueAtTime(index === 0 ? 0.16 : 0.1, when + offset + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, when + offset + 0.25);
      osc.connect(gain);
      gain.connect(master);
      osc.start(when + offset);
      osc.stop(when + offset + 0.3);
    });
  }

  function buildDrone(profile) {
    const droneGain = ctx.createGain();
    droneGain.gain.value = 0.4;
    const lowpass = ctx.createBiquadFilter();
    lowpass.type = "lowpass";
    lowpass.frequency.value = profile.filter;
    droneGain.connect(lowpass);
    lowpass.connect(master);

    profile.drone.forEach((ratio, index) => {
      const osc = ctx.createOscillator();
      osc.type = index === 0 ? "sine" : "triangle";
      osc.frequency.value = profile.root * ratio;
      osc.detune.value = index * 6;
      osc.connect(droneGain);
      osc.start();
      layers.push(osc);
    });

    const lfo = ctx.createOscillator();
    lfo.frequency.value = 0.05;
    const lfoGain = ctx.createGain();
    lfoGain.gain.value = profile.filter * 0.35;
    lfo.connect(lfoGain);
    lfoGain.connect(lowpass.frequency);
    lfo.start();
    layers.push(lfo);
  }

  function buildWind(amount) {
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer(3);
    src.loop = true;
    const band = ctx.createBiquadFilter();
    band.type = "bandpass";
    band.frequency.value = 380;
    band.Q.value = 0.7;
    const gain = ctx.createGain();
    gain.gain.value = amount;
    src.connect(band);
    band.connect(gain);
    gain.connect(master);
    src.start();
    layers.push(src);
  }

  function buildHiss(amount) {
    const src = ctx.createBufferSource();
    src.buffer = noiseBuffer(2);
    src.loop = true;
    const filter = ctx.createBiquadFilter();
    filter.type = "highpass";
    filter.frequency.value = 2400;
    const gain = ctx.createGain();
    gain.gain.value = amount;
    src.connect(filter);
    filter.connect(gain);
    gain.connect(master);
    src.start();
    layers.push(src);
  }

  function schedule() {
    if (!running || !ctx) return;
    const profile = PROFILES[currentId] || PROFILES.menu;
    const when = ctx.currentTime + 0.06;

    const semitone = profile.arp[step % profile.arp.length];
    playNote(
      profile.root * Math.pow(2, semitone / 12),
      when,
      profile.arpDur,
      profile.arpType,
      profile.arpGain,
      profile.filter * 2.2
    );

    if (profile.bass) {
      playNote(
        profile.root * Math.pow(2, profile.bass / 12),
        when,
        profile.stepMs / 1000,
        "square",
        profile.bassGain,
        900
      );
    }
    if (profile.hat && step % 2 === 1) hat(when);
    if (profile.heart && step % 6 === 0) heartbeat(when);

    step += 1;
    stepTimer = window.setTimeout(schedule, profile.stepMs);
  }

  function teardown() {
    running = false;
    if (stepTimer) {
      window.clearTimeout(stepTimer);
      stepTimer = null;
    }
    layers.forEach((node) => {
      try {
        if (node.stop) node.stop();
        node.disconnect();
      } catch (_) {
        /* already stopped */
      }
    });
    layers = [];
    if (master) {
      try {
        master.disconnect();
      } catch (_) {
        /* ignore */
      }
      master = null;
    }
  }

  let fadeTimer = null;

  function build() {
    const profile = PROFILES[currentId];
    master = ctx.createGain();
    master.gain.value = 0.9;
    master.connect(ctx.destination);

    buildDrone(profile);
    if (profile.wind) buildWind(profile.wind);
    if (profile.hiss) buildHiss(profile.hiss);

    step = 0;
    running = true;
    schedule();
  }

  function startSynth(personaId) {
    const nextId = PROFILES[personaId] ? personaId : "menu";
    stopAudio();
    if (stopTimer) {
      window.clearTimeout(stopTimer);
      stopTimer = null;
    }
    if (switchTimer) {
      window.clearTimeout(switchTimer);
      switchTimer = null;
    }
    if (fadeTimer) {
      window.clearTimeout(fadeTimer);
      fadeTimer = null;
    }
    const c = ensureContext();
    if (!c) return;

    const swap = () => {
      currentId = nextId;
      teardown();
      paint();
      if (enabled) build();
    };

    if (running && master) {
      // Crossfade: stop sequencing, fade the old bus, rebuild after it is silent.
      if (stepTimer) {
        window.clearTimeout(stepTimer);
        stepTimer = null;
      }
      const old = master;
      const now = c.currentTime;
      try {
        old.gain.cancelScheduledValues(now);
        old.gain.setValueAtTime(old.gain.value, now);
        old.gain.linearRampToValueAtTime(0.0001, now + 0.32);
      } catch (_) {
        /* ignore */
      }
      running = false;
      fadeTimer = window.setTimeout(swap, 340);
    } else {
      swap();
    }

    currentId = nextId;
    paint();
  }

  function start(id) {
    const nextId = TRACKS[id] ? id : PROFILES[id] ? id : "speedrunner";
    if (TRACKS[nextId]) {
      playTrack(nextId);
    } else {
      startSynth(nextId);
    }
  }

  function stop() {
    if (fadeTimer) {
      window.clearTimeout(fadeTimer);
      fadeTimer = null;
    }
    if (switchTimer) {
      window.clearTimeout(switchTimer);
      switchTimer = null;
    }
    teardown();
    savePositions();
    if (audioEl && !audioEl.paused) {
      setMusicGain(0, 0.4);
      if (stopTimer) window.clearTimeout(stopTimer);
      stopTimer = window.setTimeout(() => {
        stopTimer = null;
        stopAudio();
      }, 450);
    } else {
      stopAudio();
    }
  }

  function playing() {
    return running || Boolean(audioEl && !audioEl.paused);
  }

  function setPersona(personaId) {
    const nextId = TRACKS[personaId] ? personaId : PROFILES[personaId] ? personaId : "speedrunner";
    if (enabled) {
      start(nextId);
    } else {
      currentId = nextId;
      paint();
    }
  }

  const button = document.getElementById("music-toggle");

  function paint() {
    const label = TRACKS[currentId]
      ? TRACKS[currentId].label
      : (PROFILES[currentId] || PROFILES.menu).label;
    document.dispatchEvent(
      new CustomEvent("hotline:music", {
        detail: { id: currentId, playing: playing(), blocked, enabled, label },
      })
    );
    if (!button) return;
    button.setAttribute("aria-pressed", String(enabled));
    button.textContent = !enabled ? "Music off" : blocked ? "Play music" : "Music on";
    button.title = !enabled
      ? "Music off"
      : blocked
        ? "Browser blocked autoplay. Click to start the theme."
        : `Playing: ${label}`;
    button.setAttribute("aria-label", button.title);
  }

  if (button) {
    button.addEventListener("click", () => {
      if (enabled && blocked) {
        start(themeId());
        return;
      }
      enabled = !enabled;
      localStorage.setItem(KEY, enabled ? "on" : "off");
      if (enabled) start(themeId());
      else {
        blocked = false;
        stop();
      }
      paint();
    });
  }

  function autoStart() {
    if (!enabled) return;
    // With no shipped file tracks, wait for a gesture before starting the synth score.
    if (!Object.keys(TRACKS).length) return;
    ensureTheme();
  }

  paint();
  window.HotlineMusic = {
    start,
    stop,
    ensureTheme,
    setPersona: (personaId) => {
      setPersona(personaId);
      paint();
    },
    isEnabled: () => enabled,
    isRunning: playing,
    isBlocked: () => blocked,
    current: () => currentId,
    state: () => ({
      id: currentId,
      playing: playing(),
      blocked,
      enabled,
      ducked: speechDepth > 0,
      time: audioEl ? audioEl.currentTime : 0,
    }),
    theme: () =>
      TRACKS[currentId]
        ? TRACKS[currentId].label
        : (PROFILES[currentId] || PROFILES.menu).label,
    duck: speechStart,
    unduck: speechEnd,
    setLevel: (value) => {
      if (master) master.gain.value = value;
      if (usingGraph) setMusicGain(value, 0.2);
      else if (audioEl) audioEl.volume = value;
    },
  };

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", autoStart);
  } else {
    autoStart();
  }
})();
