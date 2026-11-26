// Remembers which persona the visitor chose. Cosmetic only: the server never reads it.
// The saved id is checked against the list the server rendered into the page, so a stale
// or hand-edited value is ignored. Entries expire after 24 hours so a shared demo
// machine starts fresh.
(function () {
  const KEY = "hotline-persona";
  const TTL_MS = 24 * 60 * 60 * 1000;

  function all() {
    const el = document.getElementById("persona-data");
    if (!el) return [];
    try {
      const list = JSON.parse(el.textContent);
      return Array.isArray(list) ? list : [];
    } catch (_) {
      return [];
    }
  }

  function clear() {
    try {
      localStorage.removeItem(KEY);
    } catch (_) {
      /* storage blocked: nothing to clear */
    }
  }

  function get() {
    try {
      const saved = JSON.parse(localStorage.getItem(KEY) || "null");
      if (!saved || typeof saved.id !== "string" || typeof saved.at !== "number") return null;
      if (Date.now() - saved.at > TTL_MS) {
        clear();
        return null;
      }
      return all().find((p) => p.id === saved.id) || null;
    } catch (_) {
      return null;
    }
  }

  function set(id) {
    if (!all().some((p) => p.id === id)) return false;
    try {
      localStorage.setItem(KEY, JSON.stringify({ id: id, at: Date.now() }));
      return true;
    } catch (_) {
      return false; // private mode: the persona simply is not remembered
    }
  }

  window.HotlinePersona = { all: all, get: get, set: set, clear: clear };

  // Workspace: show who is on shift and tint the accent.
  const badge = document.getElementById("ws-persona");
  if (badge) {
    const persona = get();
    if (persona) {
      document.documentElement.style.setProperty("--persona", persona.accent);
      document.getElementById("ws-persona-name").textContent = `On shift: ${persona.name}`;
      badge.hidden = false;
    }
  }
})();
