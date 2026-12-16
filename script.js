/* Navigation is an enhancement. Every page and link works without JavaScript. */
(() => {
  const nav = document.querySelector(".nav");
  const toggle = document.getElementById("navToggle");
  const menu = document.getElementById("navMenu");
  if (!nav || !toggle || !menu) return;
  const mobile = window.matchMedia("(max-width: 760px)");
  const links = [...menu.querySelectorAll("a")];
  const closeMenu = (restoreFocus = false) => {
    toggle.setAttribute("aria-expanded", "false");
    menu.classList.remove("open");
    if (restoreFocus && mobile.matches) toggle.focus();
  };
  toggle.hidden = false;
  nav.classList.add("nav-ready");
  // Keep anchor targets below the real header height, including enlarged text.
  const header = nav.closest("header");
  const updateScrollOffset = () => {
    document.documentElement.style.setProperty(
      "--scroll-offset",
      `${Math.ceil(header.getBoundingClientRect().height) + 24}px`,
    );
  };
  if ("ResizeObserver" in window) {
    new ResizeObserver(updateScrollOffset).observe(header);
  }
  window.addEventListener("resize", updateScrollOffset, { passive: true });
  updateScrollOffset();
  toggle.addEventListener("click", () => {
    const open = toggle.getAttribute("aria-expanded") !== "true";
    toggle.setAttribute("aria-expanded", String(open));
    menu.classList.toggle("open", open);
  });
  links.forEach((link) =>
    link.addEventListener("click", () => {
      const target =
        link.pathname === location.pathname && link.hash
          ? document.getElementById(link.hash.slice(1))
          : null;
      closeMenu();
      if (mobile.matches && target) {
        // Move focus out of the closing disclosure to the destination being read.
        target.setAttribute("tabindex", "-1");
        target.focus({ preventScroll: true });
        target.addEventListener(
          "blur",
          () => target.removeAttribute("tabindex"),
          { once: true },
        );
      }
    }),
  );
  document.addEventListener("keydown", (event) => {
    if (
      event.key === "Escape" &&
      toggle.getAttribute("aria-expanded") === "true"
    )
      closeMenu(true);
  });
  document.addEventListener("click", (event) => {
    if (event.target instanceof Node && !nav.contains(event.target))
      closeMenu();
  });
  nav.addEventListener("focusout", (event) => {
    if (
      event.relatedTarget instanceof Node &&
      !nav.contains(event.relatedTarget)
    )
      closeMenu();
  });
  mobile.addEventListener("change", () => {
    const focusIsInMenu = menu.contains(document.activeElement);
    closeMenu(mobile.matches && focusIsInMenu);
  });
  const sections = links
    .map((link) => {
      if (link.pathname !== location.pathname || !link.hash) return null;
      return document.getElementById(link.hash.slice(1));
    })
    .filter(Boolean);
  if (!sections.length) return;
  // Coalesce scroll work; there is no animation loop or scroll-revealed content.
  let queued = false;
  const markCurrent = () => {
    queued = false;
    let current = "";
    const cutoff = header.getBoundingClientRect().height + 32;
    for (const section of sections) {
      if (section.getBoundingClientRect().top <= cutoff)
        current = `#${section.id}`;
    }
    if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 2)
      current = "#social";
    links.forEach((link) => {
      if (link.hash === current) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });
  };
  const schedule = () => {
    if (!queued) {
      queued = true;
      requestAnimationFrame(markCurrent);
    }
  };
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule, { passive: true });
  window.addEventListener("pageshow", schedule);
  markCurrent();
})();

// The drawing uses the Studio home pose. SVG rotations run clockwise.
(() => {
  const elbow = document.getElementById("elbow");
  if (!elbow) return;
  const arm = document.getElementById("forearm");
  const degrees = document.getElementById("degrees");
  function draw() {
    const joint2 = elbow.valueAsNumber;
    arm.setAttribute("transform", "rotate(" + (-69 - joint2) + ")");
    document.getElementById("wrist-label").setAttribute("transform", "rotate(" + (69 + joint2) + ")");
    degrees.value = joint2.toString().replace("-", "−") + "°";
    elbow.setAttribute("aria-valuetext", joint2 + " degrees");
  }
  elbow.addEventListener("input", draw);
  document.getElementById("reset").addEventListener("click", () => {
    elbow.value = elbow.defaultValue;
    draw();
  });
  draw();
  elbow.closest(".sweep").hidden = false;

})();

// Keep Play available even when the device requests reduced motion.
(() => {
  const mark = document.getElementById("watermark");
  const button = document.getElementById("backgroundToggle");
  if (!mark || !button) return;
  const preference = matchMedia("(prefers-reduced-motion: reduce)");
  function setPaused(paused) {
    mark.classList.toggle("paused", paused);
    mark.classList.toggle("opted-in", preference.matches && !paused);
    button.classList.toggle("paused", paused);
    button.title = paused ? "Play background rotation" : "Pause background rotation";
    button.setAttribute("aria-label", button.title);
  }
  setPaused(preference.matches);
  button.hidden = false;
  button.addEventListener("click", () => setPaused(!mark.classList.contains("paused")));
  preference.addEventListener("change", () => setPaused(preference.matches));
})();

// One collection serves both the sliding view and the complete, filterable grid.
(() => {
  const list = document.getElementById("workCarousel");
  if (!list) return;
  const cards = [...list.children];
  const browse = document.getElementById("browse");
  const [previous, next] = browse.querySelectorAll("button");
  const range = document.getElementById("range");
  const expand = document.getElementById("expand");
  const filters = document.querySelector(".filters");
  const buttons = [...filters.querySelectorAll("button")];
  const reduced = matchMedia("(prefers-reduced-motion: reduce)");
  let grid, frame;
  function filter(button) {
    const field = button.dataset.filter;
    buttons.forEach(item => item.setAttribute("aria-pressed", String(item === button)));
    cards.forEach(card => {
      card.hidden = field !== "all" && !card.dataset.fields.split(" ").includes(field);
    });
    const count = cards.filter(card => !card.hidden).length;
    document.getElementById("matches").textContent =
      count + (count === 1 ? " project" : " projects") + " shown.";
  }
  buttons.forEach(button => button.addEventListener("click", () => filter(button)));
  function step() {
    return cards[1].getBoundingClientRect().left - cards[0].getBoundingClientRect().left;
  }
  const index = () => Math.max(0, Math.round(list.scrollLeft / step()));
  function go(position) {
    const left = Math.max(0, Math.min(cards.length - 1, position)) * step();
    list.scrollTo({ left, behavior: reduced.matches ? "instant" : "smooth" });
  }
  function update() {
    frame = null;
    if (grid) return;
    const first = index() + 1;
    const count = Math.max(1, Math.round(list.clientWidth / step()));
    const last = Math.min(cards.length, first + count - 1);
    const label = (count === 1 ? first : first + "–" + last) + " of " + cards.length;
    if (range.textContent !== label) {
      range.textContent = label;
      browse.style.setProperty("--start", 100 * (first - 1) / cards.length + "%");
      browse.style.setProperty("--width", 100 * (last - first + 1) / cards.length + "%");
    }
    previous.setAttribute("aria-disabled", String(first === 1));
    next.setAttribute("aria-disabled", String(last === cards.length));
  }
  function schedule() {
    if (!frame) frame = requestAnimationFrame(update);
  }
  function mode() {
    const all = ["#archive", "#quant", "#workCarousel"].includes(location.hash);
    if (grid === all && location.hash !== "#quant") return;
    grid = all;
    cards.forEach(card => card.hidden = false);
    buttons.forEach((button, i) => button.setAttribute("aria-pressed", String(!i)));
    document.getElementById("matches").textContent = "";
    filters.hidden = !grid;
    browse.hidden = grid;
    expand.href = grid ? "#work" : "#archive";
    expand.querySelector("span").textContent = grid ? "Back to gallery" : "View all " + cards.length + " projects";
    expand.hidden = false;
    list.classList.toggle("rail", !grid);
    if (grid) list.removeAttribute("tabindex");
    else list.tabIndex = 0;
    list.scrollLeft = 0;
    update();
    if (location.hash === "#quant") document.getElementById("quant").scrollIntoView();
  }
  window.addEventListener("hashchange", mode);
  mode();
  list.addEventListener("scroll", schedule, { passive: true });
  if ("ResizeObserver" in window) new ResizeObserver(schedule).observe(list);
  window.addEventListener("resize", schedule, { passive: true });
  previous.addEventListener("click", () => go(index() - 1));
  next.addEventListener("click", () => go(index() + 1));
  list.addEventListener("keydown", (event) => {
    if (grid || event.altKey || event.ctrlKey || event.metaKey) return;
    const positions = { ArrowLeft: index() - 1, ArrowRight: index() + 1,
      Home: 0, End: cards.length - 1 };
    if (!Object.hasOwn(positions, event.key)) return;
    event.preventDefault();
    const target = Math.max(0, Math.min(cards.length - 1,
      event.target === list ? positions[event.key] :
      cards.indexOf(event.target.closest("li")) + (event.key === "ArrowLeft" ? -1 : 1)));
    const position = ["Home", "End"].includes(event.key) ? positions[event.key] : target;
    if (event.target !== list) cards[position].querySelector("h3 a").focus({ preventScroll: true });
    go(position);
  });
  // Native horizontal scrolling handles touch, pen, trackpad and Shift + wheel.
  // Delay mouse capture until actual movement so clicks and modifier keys still work.
  let drag, suppressClick = false;
  list.addEventListener("dragstart", event => { if (!grid) event.preventDefault(); });
  list.addEventListener("pointerdown", event => {
    suppressClick = false;
    if (grid || event.pointerType !== "mouse" || event.button !== 0) return;
    drag = { x: event.clientX, left: list.scrollLeft, id: event.pointerId };
  });
  window.addEventListener("pointermove", event => {
    if (!drag || drag.id !== event.pointerId || !event.buttons) return;
    const delta = drag.x - event.clientX;
    if (!suppressClick && Math.abs(delta) < 6) return;
    if (!suppressClick) {
      suppressClick = true;
      list.classList.add("dragging");
      list.setPointerCapture(event.pointerId);
    }
    list.scrollLeft = drag.left + delta;
  });
  function finish(event) {
    if (!drag || drag.id !== event.pointerId) return;
    drag = null;
    if (!suppressClick) return;
    const position = index();
    list.classList.remove("dragging");
    go(position);
    setTimeout(() => { suppressClick = false; }, 0);
  }
  window.addEventListener("pointerup", finish);
  window.addEventListener("pointercancel", finish);
  list.addEventListener("click", event => {
    if (suppressClick) event.preventDefault();
  }, true);
})();
