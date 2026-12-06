/* Grano Alto: efectos de la landing de muestra. Sin este archivo la página se ve completa y quieta. */
(() => {
  const raiz = document.documentElement;
  raiz.classList.add("js");
  const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fino = matchMedia("(pointer: fine)").matches;
  requestAnimationFrame(() => requestAnimationFrame(() => raiz.classList.add("listo")));

  /* Titulares que entran palabra por palabra */
  document.querySelectorAll("[data-palabras]").forEach((h) => {
    const t = h.textContent.trim();
    h.setAttribute("aria-label", t);
    h.textContent = "";
    t.split(" ").forEach((p, i, todas) => {
      const s = document.createElement("span");
      s.className = "g-palabra";
      s.setAttribute("aria-hidden", "true");
      s.style.setProperty("--i", i);
      s.textContent = p;
      h.append(s);
      if (i < todas.length - 1) h.append(" ");
    });
  });

  /* Aparecer al entrar en pantalla */
  const ver = new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add("visto"); ver.unobserve(e.target); }
  }), { threshold: 0.25 });
  document.querySelectorAll("[data-palabras], .g-plato").forEach((el) => ver.observe(el));

  /* El vaso del héroe gira con el scroll y sigue un poco al puntero */
  const vaso = document.querySelector("[data-vaso]");
  if (vaso && !quieto) {
    let giro = 0, inclina = 78, meta = 0, metaInc = 78, px = 0;
    const pinta = () => {
      giro += (meta - giro) * 0.08;
      inclina += (metaInc - inclina) * 0.08;
      vaso.cameraOrbit = `${giro.toFixed(2)}deg ${inclina.toFixed(2)}deg auto`;
      requestAnimationFrame(pinta);
    };
    const calcula = () => {
      const k = Math.min(1, scrollY / innerHeight);
      meta = scrollY * 0.35 + px * 25 + performance.now() * 0.004;
      metaInc = 78 - k * 18;
    };
    addEventListener("scroll", calcula, { passive: true });
    if (fino) addEventListener("pointermove", (ev) => { px = ev.clientX / innerWidth - 0.5; calcula(); }, { passive: true });
    setInterval(calcula, 50);
    vaso.addEventListener("load", () => requestAnimationFrame(pinta), { once: true });
    if (vaso.loaded) requestAnimationFrame(pinta);
  }

  /* Luz que sigue al puntero */
  if (fino && !quieto) {
    document.querySelectorAll("[data-heroe], [data-luz]").forEach((el) => {
      el.addEventListener("pointermove", (ev) => {
        const r = el.getBoundingClientRect();
        el.style.setProperty("--mx", `${ev.clientX - r.left}px`);
        el.style.setProperty("--my", `${ev.clientY - r.top}px`);
      });
    });
  }

  /* Tarjetas que se inclinan y su video al pasar */
  if (fino && !quieto) {
    document.querySelectorAll("[data-inclina]").forEach((el) => {
      const v = el.querySelector("video");
      el.addEventListener("pointermove", (ev) => {
        const r = el.getBoundingClientRect();
        const x = (ev.clientX - r.left) / r.width - 0.5, y = (ev.clientY - r.top) / r.height - 0.5;
        el.style.setProperty("--rx", `${(-y * 9).toFixed(2)}deg`);
        el.style.setProperty("--ry", `${(x * 11).toFixed(2)}deg`);
        el.style.setProperty("--bx", `${(x + 0.5) * 100}%`);
        el.style.setProperty("--by", `${(y + 0.5) * 100}%`);
      });
      el.addEventListener("pointerenter", () => { if (v) { v.muted = true; v.play().then(() => v.classList.add("sonando")).catch(() => {}); } });
      el.addEventListener("pointerleave", () => {
        el.style.setProperty("--rx", "0deg"); el.style.setProperty("--ry", "0deg");
        if (v) { v.pause(); v.classList.remove("sonando"); }
      });
    });
  }

  /* Botones magnéticos */
  if (fino && !quieto) {
    document.querySelectorAll("[data-iman]").forEach((b) => {
      b.addEventListener("pointermove", (ev) => {
        const r = b.getBoundingClientRect();
        b.style.setProperty("--tx", `${((ev.clientX - r.left) / r.width - 0.5) * 14}px`);
        b.style.setProperty("--ty", `${((ev.clientY - r.top) / r.height - 0.5) * 10}px`);
      });
      b.addEventListener("pointerleave", () => { b.style.setProperty("--tx", "0px"); b.style.setProperty("--ty", "0px"); });
    });
  }

  /* Cifras que cuentan */
  const fmt = new Intl.NumberFormat("es-DO");
  const contar = new IntersectionObserver((es) => es.forEach((e) => {
    if (!e.isIntersecting) return;
    contar.unobserve(e.target);
    const el = e.target, fin = +el.dataset.contar, t0 = performance.now();
    const paso = (t) => {
      const k = Math.min(1, (t - t0) / 1600);
      el.textContent = fmt.format(Math.round(fin * (1 - Math.pow(1 - k, 4)))).replace(",", ".");
      if (k < 1) requestAnimationFrame(paso);
    };
    requestAnimationFrame(paso);
  }), { threshold: 0.6 });
  if (!quieto) document.querySelectorAll("[data-contar]").forEach((el) => contar.observe(el));
})();
