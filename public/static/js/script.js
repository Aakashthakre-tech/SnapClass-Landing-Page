(() => {
  const SNAPCLASS_STATS = {
    students: { value: 1200, suffix: "+" },
    accuracy: { value: 98, suffix: "%" },
    classrooms: { value: 40, suffix: "+" }
  };
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const revealItems = document.querySelectorAll(".reveal");
  const setVisible = (element) => element.classList.add("is-visible");

  document.querySelectorAll(".feature-grid .feature-card").forEach((card, index) => {
    const desktopDelays = [0, 100, 0, 100, 200, 0];
    card.style.setProperty("--reveal-delay", `${desktopDelays[index] || 0}ms`);
  });

  if ("IntersectionObserver" in window && !reduceMotion) {
    const revealObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (entry.isIntersecting) {
          setVisible(entry.target);
          observer.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12 });
    revealItems.forEach((item) => revealObserver.observe(item));
  } else {
    revealItems.forEach(setVisible);
  }

  const nav = document.querySelector(".site-nav");
  const updateNav = () => {
    if (nav) nav.classList.toggle("is-scrolled", window.scrollY > 20);
  };
  updateNav();
  window.addEventListener("scroll", updateNav, { passive: true });

  const countElements = document.querySelectorAll("[data-count]");
  const countUp = (element) => {
    const stat = SNAPCLASS_STATS[element.dataset.count];
    if (!stat || element.dataset.counted === "true") return;
    element.dataset.counted = "true";
    if (reduceMotion) {
      element.textContent = stat.value.toLocaleString();
      return;
    }

    const startedAt = performance.now();
    const duration = 1000;
    const renderFrame = (now) => {
      const progress = Math.min((now - startedAt) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      const value = Math.round(stat.value * eased);
      element.textContent = value.toLocaleString();
      if (progress < 1) window.requestAnimationFrame(renderFrame);
    };
    window.requestAnimationFrame(renderFrame);
  };

  if ("IntersectionObserver" in window && !reduceMotion) {
    const statsObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        countElements.forEach(countUp);
        observer.disconnect();
      });
    }, { threshold: 0.35 });
    const statsSection = document.querySelector(".stats-section");
    if (statsSection) statsObserver.observe(statsSection);
  } else {
    countElements.forEach(countUp);
  }

  const workflowSection = document.querySelector("#workflow");
  const litPanels = new WeakSet();
  const lightSteps = (panel) => {
    if (!panel || litPanels.has(panel)) return;
    litPanels.add(panel);
    const steps = panel.querySelectorAll(".home-flow-steps li");
    steps.forEach((step, index) => {
      window.setTimeout(() => step.classList.add("is-lit"), reduceMotion ? 0 : index * 500);
    });
  };
  const activePanel = () => document.querySelector('[data-workflow-panel]:not([hidden])');

  if (workflowSection && "IntersectionObserver" in window && !reduceMotion) {
    const workflowObserver = new IntersectionObserver((entries, observer) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        lightSteps(activePanel());
        observer.disconnect();
      }
    }, { threshold: 0.2 });
    workflowObserver.observe(workflowSection);
  } else {
    lightSteps(activePanel());
  }

  const tabs = Array.from(document.querySelectorAll("[data-workflow-tab]"));
  const activateTab = (tab) => {
    tabs.forEach((item) => {
      const selected = item === tab;
      item.classList.toggle("is-active", selected);
      item.setAttribute("aria-selected", String(selected));
      item.tabIndex = selected ? 0 : -1;
      const panel = document.querySelector(`[data-workflow-panel="${item.dataset.workflowTab}"]`);
      if (panel) panel.hidden = !selected;
    });
    const selectedPanel = document.querySelector(`[data-workflow-panel="${tab.dataset.workflowTab}"]`);
    if (workflowSection && workflowSection.dataset.entered === "true") lightSteps(selectedPanel);
  };
  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => activateTab(tab));
    tab.addEventListener("keydown", (event) => {
      if (!["ArrowLeft", "ArrowRight", "Home", "End"].includes(event.key)) return;
      event.preventDefault();
      const nextIndex = event.key === "Home" ? 0
        : event.key === "End" ? tabs.length - 1
          : (index + (event.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length;
      tabs[nextIndex].focus();
      activateTab(tabs[nextIndex]);
    });
  });

  if (workflowSection && "IntersectionObserver" in window && !reduceMotion) {
    const enteredObserver = new IntersectionObserver((entries, observer) => {
      if (entries.some((entry) => entry.isIntersecting)) {
        workflowSection.dataset.entered = "true";
        observer.disconnect();
      }
    }, { threshold: 0.2 });
    enteredObserver.observe(workflowSection);
  }

  document.querySelectorAll("[data-wave-toggle]").forEach((button) => {
    const card = button.closest(".feature-card");
    if (!card) return;
    button.addEventListener("click", () => {
      const playing = card.classList.toggle("is-playing");
      button.setAttribute("aria-pressed", String(playing));
      button.setAttribute("aria-label", playing ? "Pause voice attendance waveform" : "Play voice attendance waveform");
      button.innerHTML = playing
        ? '<i class="bi bi-pause-fill" aria-hidden="true"></i> Pause waveform'
        : '<i class="bi bi-play-fill" aria-hidden="true"></i> Preview waveform';
    });
  });
})();
