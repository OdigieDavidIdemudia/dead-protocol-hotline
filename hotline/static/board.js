// The switchboard: one lamp per fixture the demo can dial. Everything on it comes from a real
// value. Lamps are the fixture targets the server lists, a packet is one step of the
// transcript (client steps go out, server steps come back), and a lamp's colour is the
// fixture's recorded outcome. Nothing is random and nothing moves without a step behind it.
(function () {
  const list = document.getElementById("board-lamps");
  const dataEl = document.getElementById("board-data");
  if (!list || !dataEl) return;

  let targets = [];
  try {
    targets = JSON.parse(dataEl.textContent);
  } catch (_) {
    return;
  }

  const OUTCOME_TEXT = {
    ok: "answered",
    error: "error reply",
    timeout: "no answer",
    refused: "refused",
    malformed: "garbled",
  };
  const status = document.getElementById("board-status");

  // Most fixtures share one host. Any lamp on a different host shows it, so labels stay unambiguous.
  const hostCounts = {};
  targets.forEach((t) => {
    hostCounts[t.host] = (hostCounts[t.host] || 0) + 1;
  });
  const commonHost = Object.keys(hostCounts).sort((a, b) => hostCounts[b] - hostCounts[a])[0];

  const lamps = targets.map((target) => {
    const li = document.createElement("li");
    li.className = "lamp";
    li.dataset.state = "dead";

    const caller = document.createElement("span");
    caller.className = "lamp__caller";
    caller.setAttribute("aria-hidden", "true");

    const cable = document.createElement("span");
    cable.className = "lamp__cable";
    cable.setAttribute("aria-hidden", "true");

    const bulb = document.createElement("span");
    bulb.className = "lamp__bulb";
    bulb.setAttribute("aria-hidden", "true");

    const label = document.createElement("span");
    label.className = "lamp__label";
    const selector = target.selector === "" ? "(root)" : target.selector;
    const shown = target.match === "prefix" ? `${selector}\u2026` : selector;
    label.textContent = target.host === commonHost ? shown : `${target.host} ${shown}`;
    label.title = `${target.label} (${target.host}:${target.port})`;

    const state = document.createElement("span");
    state.className = "lamp__state";
    state.textContent = "idle";

    li.append(caller, cable, bulb, label, state);
    list.appendChild(li);
    return { target, li, cable, state, current: "dead" };
  });

  let active = null;

  function setState(lamp, name, text) {
    lamp.current = name;
    lamp.li.dataset.state = name;
    lamp.li.dataset.outcome = name === "dead" ? "" : lamp.target.outcome;
    lamp.state.textContent = text;
  }

  function sameHost(target, request) {
    return (
      target.host.toLowerCase() === String(request.host).trim().toLowerCase() &&
      target.port === Number(request.port)
    );
  }

  function lampForRequest(request) {
    const exact = lamps.find(
      (l) => l.target.match === "exact" && sameHost(l.target, request) && l.target.selector === request.selector
    );
    if (exact) return exact;
    // Longest matching prefix, as the server's replay transport does.
    return (
      lamps
        .filter(
          (l) =>
            l.target.match === "prefix" &&
            sameHost(l.target, request) &&
            request.selector.startsWith(l.target.selector)
        )
        .sort((a, b) => b.target.selector.length - a.target.selector.length)[0] || null
    );
  }

  function setActive(lamp) {
    if (active && active !== lamp) active.li.classList.remove("is-active");
    active = lamp;
    if (lamp) lamp.li.classList.add("is-active");
  }

  function announce(text) {
    if (status) status.textContent = text;
  }

  function sendPacket(lamp, direction) {
    const packet = document.createElement("i");
    packet.className = `lamp__packet lamp__packet--${direction}`;
    packet.addEventListener("animationend", () => packet.remove());
    lamp.cable.appendChild(packet);
    // With reduced motion there is no animation, so there is no animationend either.
    window.setTimeout(() => packet.remove(), 600);
  }

  document.addEventListener("hotline:dial", (event) => {
    const lamp = lampForRequest(event.detail);
    setActive(lamp);
    if (lamp) {
      setState(lamp, "dialing", "dialling");
      announce(`Dialling ${lamp.target.host}:${lamp.target.port}.`);
    } else {
      announce("No lamp on this board matches that target.");
    }
  });

  document.addEventListener("hotline:run", (event) => {
    const lamp = lamps.find((l) => l.target.fixture_id === event.detail.data.fixture.id);
    if (!lamp) return;
    setActive(lamp);
    setState(lamp, "connected", "connected");
  });

  document.addEventListener("hotline:row", (event) => {
    if (!active) return;
    const { dir, term } = event.detail;
    if (dir === "client") {
      sendPacket(active, "out");
    } else if (dir === "server") {
      sendPacket(active, "back");
      const outcome = active.target.outcome;
      setState(active, "result", OUTCOME_TEXT[outcome] || outcome);
      if (term) {
        announce(
          `${active.target.host}:${active.target.port} ${active.target.selector || "(root)"} \u2014 ${
            OUTCOME_TEXT[outcome] || outcome
          }.`
        );
        active.li.classList.remove("is-pulse");
        // Restart the pulse animation on the lamp that just heard the terminator.
        void active.li.offsetWidth;
        active.li.classList.add("is-pulse");
      }
    } else {
      // A transport step: the fixture records silence or a dropped line.
      setState(active, "result", OUTCOME_TEXT[active.target.outcome] || "no answer");
    }
  });

  // A dial with no answer at all (unknown target, bridge down): the lamp goes out.
  document.addEventListener("hotline:fail", () => {
    if (active && active.current === "dialing") {
      setState(active, "dead", "no line");
    }
  });
})();
