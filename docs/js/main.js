/**
 * SYFHA Tech Systems — comportements du site.
 * Trois choses seulement : le menu mobile, l'apparition douce des sections
 * sous la ligne de flottaison, et le formulaire de contact.
 * Le site reste entièrement lisible et navigable si ce script ne se charge pas.
 */
(() => {
  "use strict";

  const EMAIL = "syfhatechsysteme@gmail.com";
  const WHATSAPP = "https://wa.me/2290143184706";

  document.addEventListener("DOMContentLoaded", () => {
    initNav();
    initReveal();
    initFab();
    initYear();
    initContactForm();
  });

  /* Menu mobile ---------------------------------------------------------- */
  function initNav() {
    const header = document.querySelector(".site-header");
    const toggle = header?.querySelector(".nav-toggle");
    if (!header || !toggle) return;

    const setOpen = (open) => {
      header.classList.toggle("is-open", open);
      document.documentElement.classList.toggle("nav-locked", open);
      toggle.setAttribute("aria-expanded", String(open));
      toggle.setAttribute("aria-label", open ? "Fermer le menu" : "Ouvrir le menu");
    };
    const isOpen = () => header.classList.contains("is-open");

    toggle.addEventListener("click", () => setOpen(!isOpen()));
    header.addEventListener("click", (e) => {
      if (e.target instanceof Element && e.target.closest(".nav a")) setOpen(false);
    });
    document.addEventListener("click", (e) => {
      if (isOpen() && e.target instanceof Node && !header.contains(e.target)) setOpen(false);
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && isOpen()) {
        setOpen(false);
        toggle.focus();
      }
    });
    window.matchMedia("(min-width: 60em)").addEventListener("change", (e) => {
      if (e.matches) setOpen(false);
    });
  }

  /* Apparition douce au défilement ---------------------------------------
     Seuls les blocs situés sous la ligne de flottaison au chargement sont
     masqués, puis révélés quand ils approchent. Rien n'est jamais masqué
     durablement : filet de sécurité à 3 s, et tout est affiché à l'impression. */
  function initReveal() {
    if (!("IntersectionObserver" in window)) return;
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

    const limit = window.innerHeight * 0.92;
    const items = [...document.querySelectorAll("[data-reveal]")].filter(
      (el) => el.getBoundingClientRect().top > limit
    );
    if (!items.length) return;

    const show = (el) => el.classList.add("is-in");
    const observer = new IntersectionObserver(
      (entries) => {
        for (const entry of entries) {
          if (entry.isIntersecting) {
            show(entry.target);
            observer.unobserve(entry.target);
          }
        }
      },
      { rootMargin: "0px 0px -6% 0px", threshold: 0.04 }
    );

    for (const el of items) {
      el.classList.add("reveal");
      observer.observe(el);
    }
    window.setTimeout(() => items.forEach(show), 3000);
    window.addEventListener("beforeprint", () => items.forEach(show));
  }

  /* Bouton WhatsApp flottant : il n'apparaît qu'une fois le haut de page quitté,
     pour ne jamais recouvrir les boutons d'action du premier écran. */
  function initFab() {
    const fab = document.querySelector(".wa-fab");
    if (!fab) return;
    let waiting = false;
    const update = () => {
      fab.classList.toggle("is-visible", window.scrollY > 480);
      waiting = false;
    };
    window.addEventListener(
      "scroll",
      () => {
        if (!waiting) {
          waiting = true;
          window.requestAnimationFrame(update);
        }
      },
      { passive: true }
    );
    update();
  }

  /* Année du pied de page ------------------------------------------------- */
  function initYear() {
    const year = String(new Date().getFullYear());
    document.querySelectorAll("[data-year]").forEach((el) => {
      el.textContent = year;
    });
  }

  /* Formulaire de contact -------------------------------------------------
     Sans JavaScript, le formulaire s'envoie normalement vers FormSubmit.
     Avec JavaScript : validation en français, envoi sans quitter la page,
     et un vrai message d'échec (avec solutions de secours) si l'envoi ne passe pas. */
  function initContactForm() {
    const form = document.querySelector("#contact-form");
    if (!form) return;

    const status = form.querySelector(".form-status");
    const submit = form.querySelector('button[type="submit"]');
    const endpoint = form.action.replace("formsubmit.co/", "formsubmit.co/ajax/");
    let lastSent = 0;

    // Pré-sélection du sujet depuis le lien (?service=donnees)
    const wanted = new URLSearchParams(window.location.search).get("service");
    const select = form.elements.namedItem("service");
    if (wanted && select instanceof HTMLSelectElement) {
      if ([...select.options].some((o) => o.value === wanted)) select.value = wanted;
    }

    const rules = {
      name: (v) => (v.trim().length >= 2 ? "" : "Indiquez votre nom (2 caractères minimum)."),
      email: (v) =>
        /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? "" : "Indiquez une adresse e-mail valide.",
      phone: (v) =>
        v.trim() === "" || /^\+?[\d\s().-]{6,}$/.test(v.trim()) ? "" : "Ce numéro semble incomplet.",
      service: (v) => (v ? "" : "Choisissez le sujet qui vous correspond le mieux."),
      message: (v) =>
        v.trim().length >= 10 ? "" : "Décrivez votre besoin en quelques mots (10 caractères minimum).",
    };

    const fieldError = (name) => form.querySelector(`#error-${name}`);

    const setError = (name, message) => {
      const input = form.elements.namedItem(name);
      const slot = fieldError(name);
      if (!(input instanceof HTMLElement) || !slot) return;
      slot.textContent = message;
      if (message) input.setAttribute("aria-invalid", "true");
      else input.removeAttribute("aria-invalid");
    };

    const validate = () => {
      let firstInvalid = null;
      for (const [name, rule] of Object.entries(rules)) {
        const input = form.elements.namedItem(name);
        if (!(input instanceof HTMLInputElement || input instanceof HTMLSelectElement || input instanceof HTMLTextAreaElement)) continue;
        const message = rule(input.value);
        setError(name, message);
        if (message && !firstInvalid) firstInvalid = input;
      }
      return firstInvalid;
    };

    // L'erreur disparaît dès que le champ est corrigé
    form.addEventListener("input", (e) => {
      const el = e.target;
      if (!(el instanceof HTMLElement) || el.getAttribute("aria-invalid") !== "true") return;
      const name = el.getAttribute("name");
      if (name && rules[name]) setError(name, rules[name](el.value));
    });

    const show = (kind, nodes) => {
      status.className = `form-status is-${kind}`;
      status.replaceChildren(...nodes);
      status.scrollIntoView({ block: "nearest", behavior: "smooth" });
    };
    const text = (value) => document.createTextNode(value);
    const link = (label, href, external = false) => {
      const a = document.createElement("a");
      a.href = href;
      a.textContent = label;
      if (external) {
        a.target = "_blank";
        a.rel = "noopener noreferrer";
      }
      return a;
    };

    form.addEventListener("submit", async (e) => {
      e.preventDefault();

      const data = new FormData(form);
      // Champ piège pour les robots : on fait semblant d'accepter, sans rien envoyer
      if (String(data.get("_honey") || "").trim() !== "") {
        form.reset();
        show("ok", [text("Merci, votre message est bien parti.")]);
        return;
      }

      const invalid = validate();
      if (invalid) {
        show("error", [text("Quelques champs sont à corriger avant l'envoi.")]);
        invalid.focus();
        return;
      }

      if (Date.now() - lastSent < 5000) {
        show("error", [text("Votre message vient de partir. Patientez quelques secondes avant d'en envoyer un autre.")]);
        return;
      }

      const label = submit.textContent;
      submit.disabled = true;
      submit.textContent = "Envoi en cours…";
      status.className = "form-status";
      status.replaceChildren();

      const controller = new AbortController();
      const timer = window.setTimeout(() => controller.abort(), 15000);

      try {
        const payload = Object.fromEntries(data);
        delete payload._honey;
        const response = await fetch(endpoint, {
          method: "POST",
          headers: { "Content-Type": "application/json", Accept: "application/json" },
          body: JSON.stringify(payload),
          signal: controller.signal,
        });
        const result = await response.json().catch(() => ({}));
        if (!response.ok || !(result.success === true || result.success === "true")) {
          throw new Error(result.message || "echec");
        }
        lastSent = Date.now();
        form.reset();
        show("ok", [
          text("Merci, c'est bien reçu. On étudie votre demande et on vous répond sous 24 h ouvrées."),
        ]);
      } catch {
        const name = String(data.get("name") || "").trim();
        const message = String(data.get("message") || "").trim();
        const body = `Bonjour, je suis ${name}.\n\n${message}`.slice(0, 1500);
        show("error", [
          text("L'envoi n'a pas abouti, votre message n'est pas perdu. Écrivez-nous directement par "),
          link("WhatsApp", `${WHATSAPP}?text=${encodeURIComponent(body)}`, true),
          text(" ou par "),
          link("e-mail", `mailto:${EMAIL}?subject=${encodeURIComponent("Demande de projet")}&body=${encodeURIComponent(body)}`),
          text("."),
        ]);
      } finally {
        window.clearTimeout(timer);
        submit.disabled = false;
        submit.textContent = label;
      }
    });
  }
})();
