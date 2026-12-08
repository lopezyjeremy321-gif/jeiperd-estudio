/* Estudio Jeiperd: efectos de la web. Sin este archivo la página se ve completa y quieta.
   Con "reducir movimiento" del sistema no se mueve nada: solo funcionan el comparador y los visores 3D. */
(() => {
  const raiz = document.documentElement;
  raiz.classList.add("js");
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fino = matchMedia("(pointer: fine)").matches;
  const lang = raiz.lang || "es";

  /* 1. Titulares que se arman letra por letra (el lector de pantalla recibe la frase entera) */
  document.querySelectorAll("[data-letras]").forEach((el) => {
    el.setAttribute("aria-label", el.textContent.trim().replace(/\s+/g, " "));
    let i = 0;
    const partir = (texto, destino) => texto.split(/(\s+)/).forEach((trozo) => {
      if (!trozo) return;
      if (/^\s+$/.test(trozo)) { destino.append(" "); return; }
      const p = document.createElement("span");
      p.className = "palabra";
      p.setAttribute("aria-hidden", "true");
      for (const c of trozo) {
        const l = document.createElement("span");
        l.className = "letra";
        l.textContent = c;
        l.style.setProperty("--i", i++);
        p.append(l);
      }
      destino.append(p);
    });
    /* las palabras destacadas (<em>) conservan su etiqueta y su letra serif */
    const hijos = [...el.childNodes];
    el.textContent = "";
    hijos.forEach((h) => {
      if (h.nodeType === 3) { partir(h.textContent, el); return; }
      const copia = h.cloneNode(false);
      copia.setAttribute("aria-hidden", "true");
      partir(h.textContent, copia);
      el.append(copia);
    });
    requestAnimationFrame(() => el.classList.add("armado"));
  });

  /* 2. Videos mudos del muro y de las tarjetas: se reproducen solo a la vista */
  const vistos = new IntersectionObserver((es) => es.forEach((e) => {
    const v = e.target;
    if (e.isIntersecting && !quieto) v.play().catch(() => {});
    else v.pause();
  }), { threshold: 0.15 });
  document.querySelectorAll("video[data-auto]").forEach((v) => { v.muted = true; vistos.observe(v); });

  /* 2b. Muestrario: pestañas con las 10 marcas de demostración (flechas, Inicio y Fin; pausa lo que queda oculto) */
  document.querySelectorAll("[data-muestrario]").forEach((caja) => {
    const tabs = [...caja.querySelectorAll('[role="tab"]')];
    const elegir = (i, foco) => {
      tabs.forEach((t, k) => {
        const on = k === i;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        const p = document.getElementById(t.getAttribute("aria-controls"));
        p.hidden = !on;
        if (!on) p.querySelectorAll("video").forEach((v) => v.pause());
      });
      if (foco) tabs[i].focus();
    };
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => elegir(i, false));
      t.addEventListener("keydown", (e) => {
        const n = tabs.length;
        const j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: n - 1 }[e.key];
        if (j === undefined) return;
        e.preventDefault();
        elegir((j + n) % n, true);
      });
    });
  });

  /* 3. Luz que sigue al puntero en los héroes */
  if (fino && !quieto) {
    document.querySelectorAll("[data-luz]").forEach((el) => {
      el.addEventListener("pointermove", (ev) => {
        const r = el.getBoundingClientRect();
        el.style.setProperty("--mx", `${ev.clientX - r.left}px`);
        el.style.setProperty("--my", `${ev.clientY - r.top}px`);
      });
    });
  }

  /* 4. Inclinación 3D de tarjetas */
  if (fino && !quieto) {
    document.querySelectorAll("[data-inclina]").forEach((el) => {
      el.addEventListener("pointermove", (ev) => {
        const r = el.getBoundingClientRect();
        const x = (ev.clientX - r.left) / r.width - 0.5;
        const y = (ev.clientY - r.top) / r.height - 0.5;
        el.style.setProperty("--rx", `${(-y * 10).toFixed(2)}deg`);
        el.style.setProperty("--ry", `${(x * 12).toFixed(2)}deg`);
        el.style.setProperty("--bx", `${(x + 0.5) * 100}%`);
        el.style.setProperty("--by", `${(y + 0.5) * 100}%`);
      });
      el.addEventListener("pointerleave", () => {
        el.style.setProperty("--rx", "0deg");
        el.style.setProperty("--ry", "0deg");
      });
      const v = el.querySelector("video");
      if (v && !v.hasAttribute("data-auto")) {
        v.muted = true;
        el.addEventListener("pointerenter", () => v.play().catch(() => {}));
        el.addEventListener("pointerleave", () => v.pause());
        el.addEventListener("focusin", () => v.play().catch(() => {}));
        el.addEventListener("focusout", () => v.pause());
      }
    });
  }

  /* 5. Botones magnéticos */
  if (fino && !quieto) {
    document.querySelectorAll(".btn--primary, [data-iman]").forEach((b) => {
      b.addEventListener("pointermove", (ev) => {
        const r = b.getBoundingClientRect();
        b.style.setProperty("--tx", `${((ev.clientX - r.left) / r.width - 0.5) * 12}px`);
        b.style.setProperty("--ty", `${((ev.clientY - r.top) / r.height - 0.5) * 10}px`);
      });
      b.addEventListener("pointerleave", () => { b.style.setProperty("--tx", "0px"); b.style.setProperty("--ty", "0px"); });
    });
  }

  /* 6. Vista previa flotante al pasar por los servicios */
  const flota = document.querySelector(".flota");
  if (flota && fino && !quieto) {
    const img = flota.querySelector("img");
    let x = 0, y = 0, tx = 0, ty = 0, vivo = false;
    const mover = () => {
      x += (tx - x) * 0.18; y += (ty - y) * 0.18;
      flota.style.transform = `translate3d(${x}px, ${y}px, 0) rotate(${(tx - x) * 0.04}deg)`;
      if (vivo || Math.abs(tx - x) > 0.5) requestAnimationFrame(mover);
    };
    document.querySelectorAll("[data-vista]").forEach((fila) => {
      fila.addEventListener("pointerenter", (ev) => {
        img.src = fila.dataset.vista;
        tx = ev.clientX + 24; ty = ev.clientY - 120;
        if (!vivo) { x = tx; y = ty; }
        vivo = true; flota.classList.add("activa"); requestAnimationFrame(mover);
      });
      fila.addEventListener("pointermove", (ev) => { tx = ev.clientX + 24; ty = ev.clientY - 120; });
      fila.addEventListener("pointerleave", () => { vivo = false; flota.classList.remove("activa"); });
    });
  }

  /* 7. Cifras reales que cuentan al aparecer */
  const fmt = (n, dec) => new Intl.NumberFormat(lang, { minimumFractionDigits: dec, maximumFractionDigits: dec }).format(n);
  const contar = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    contar.unobserve(e.target);
    const el = e.target, fin = parseFloat(el.dataset.contar), dec = +(el.dataset.dec || 0);
    const t0 = performance.now(), dur = 1400;
    const paso = (t) => {
      const k = Math.min(1, (t - t0) / dur), suave = 1 - Math.pow(1 - k, 4);
      el.textContent = fmt(fin * suave, dec);
      if (k < 1) requestAnimationFrame(paso);
    };
    requestAnimationFrame(paso);
  }), { threshold: 0.6 });
  if (!quieto) document.querySelectorAll("[data-contar]").forEach((el) => contar.observe(el));

  /* 8. Comparador antes / después */
  document.querySelectorAll(".compara").forEach((c) => {
    const r = c.querySelector("input[type=range]");
    const poner = () => c.style.setProperty("--pos", `${r.value}%`);
    r.addEventListener("input", poner);
    poner();
  });

  /* 10. El campo del panel "escribe" ideas de lo que se puede crear */
  document.querySelectorAll("[data-escribe]").forEach((el) => {
    if (quieto) return;
    const ideas = el.dataset.escribe.split("|");
    let i = 0, n = ideas[0].length, borrando = true;
    const paso = () => {
      const t = ideas[i];
      if (borrando) { n--; if (n <= 0) { borrando = false; i = (i + 1) % ideas.length; } }
      else { n++; if (n >= ideas[i].length) { borrando = true; el.textContent = ideas[i]; return setTimeout(paso, 1800); } }
      el.textContent = ideas[i].slice(0, Math.max(0, n)) || " ";
      setTimeout(paso, borrando ? 28 : 55);
    };
    setTimeout(paso, 2200);
  });

  /* 9. Cabecera que se compacta al bajar */
  const cab = document.querySelector(".masthead");
  if (cab) {
    const marcar = () => cab.classList.toggle("bajado", scrollY > 40);
    addEventListener("scroll", marcar, { passive: true });
    marcar();
  }
})();

/* 2c. Visores 3D: cada model-viewer trae una región «Live announcements» con el mismo nombre;
   si hay dos en la página, los lectores de pantalla no las distinguen. Se les pone el nombre del modelo. */
if (window.customElements) {
  const nombra = (mv) => {
    const region = mv.shadowRoot && mv.shadowRoot.querySelector('[role="region"]');
    if (region) region.setAttribute("aria-label", "Avisos del visor 3D: " + (mv.getAttribute("alt") || "modelo"));
  };
  customElements.whenDefined("model-viewer").then(() => {
    document.querySelectorAll("model-viewer").forEach((mv) => {
      nombra(mv);
      ["load", "poster-dismissed"].forEach((ev) => mv.addEventListener(ev, () => nombra(mv)));
    });
  });
}
