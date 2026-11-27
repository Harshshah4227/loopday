(() => {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const root = document.documentElement;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  /* hero headline: word-by-word entrance */
  document.querySelectorAll("[data-split]").forEach((el) => {
    const words = el.textContent.trim().split(/\s+/);
    el.innerHTML = words.map((w, i) => `<span class="word" style="--i:${i}">${w}</span>`).join(" ");
  });

  /* manifesto: words light up with scroll */
  const man = document.getElementById("manifesto");
  const manWords = man.textContent.trim().split(/\s+/);
  man.innerHTML = manWords.map((w) => `<span class="w">${w}</span>`).join(" ");
  const manSpans = [...man.querySelectorAll(".w")];

  /* reveal on enter */
  const io = new IntersectionObserver((entries) => {
    entries.forEach((e) => {
      if (!e.isIntersecting) return;
      e.target.classList.add("is-in");
      io.unobserve(e.target);
    });
  }, { rootMargin: "0px 0px -12% 0px", threshold: 0.12 });
  document.querySelectorAll("[data-reveal]").forEach((el) => {
    const sibs = [...el.parentElement.children].filter((c) => c.hasAttribute("data-reveal"));
    el.style.setProperty("--d", `${Math.min(sibs.indexOf(el), 5) * 60}ms`);
    io.observe(el);
  });
  const line = document.getElementById("chartLine");
  if (line) line.setAttribute("pathLength", "1");

  /* session: discrete steps from scroll position */
  const session = document.getElementById("session");
  const stage = document.getElementById("stage");
  const strip = stage.querySelector(".strip");
  let step = -1;
  const setStep = (s) => {
    if (s === step) return;
    step = s;
    stage.dataset.step = s;
    const first = strip.children[0];
    const gap = parseFloat(getComputedStyle(strip).rowGap) || 0;
    strip.style.transform = `translateY(${-s * (first.getBoundingClientRect().height + gap)}px)`;
  };
  stage.querySelectorAll("[data-go]").forEach((b) => {
    b.addEventListener("click", () => {
      const s = +b.dataset.go;
      const top = session.offsetTop;
      const span = session.offsetHeight - innerHeight;
      scrollTo({ top: top + span * ((s + 0.5) / 4), behavior: reduce ? "auto" : "smooth" });
    });
  });

  /* background: dark -> light -> dark, scrubbed */
  const toLight = document.getElementById("toLight");
  const toDark = document.getElementById("toDark");
  const DARK = [29, 30, 35], LIGHT = [244, 244, 241];
  const INK_D = [245, 245, 247], INK_L = [22, 23, 27];
  const mix = (a, b, t) => a.map((v, i) => Math.round(v + (b[i] - v) * t));
  const rgb = (c, a = 1) => (a === 1 ? `rgb(${c})` : `rgba(${c},${a})`);
  // 0 when the zone's top reaches `from` of the viewport height, 1 after a further `len` of scrolling
  const zone = (el, from, len) => clamp((innerHeight * from - el.getBoundingClientRect().top) / (innerHeight * len));
  const ease = (t) => t * t * (3 - 2 * t);

  /* progress accordion */
  const pswap = document.getElementById("pswap");
  document.querySelectorAll(".acc").forEach((acc) => {
    const multi = acc.hasAttribute("data-multi");
    const items = [...acc.querySelectorAll(".acc__item")];
    items.forEach((item, i) => {
      item.querySelector(".acc__head").addEventListener("click", () => {
        const opening = !item.classList.contains("is-open");
        items.forEach((it) => {
          const on = it === item ? (multi ? opening : true) : multi ? it.classList.contains("is-open") : false;
          it.classList.toggle("is-open", on);
          it.querySelector(".acc__head").setAttribute("aria-expanded", on);
        });
        if (acc.id === "acc") pswap.dataset.state = i;
      });
    });
  });

  /* rest timer + live activity demo */
  const ring = document.getElementById("timerRing");
  const num = document.getElementById("timerNum");
  const liveNum = document.getElementById("liveNum");
  const liveBar = document.getElementById("liveBar");
  const C = 2 * Math.PI * 52;
  let left = 60;
  const fmt = (s) => `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
  const tick = () => {
    num.textContent = fmt(left);
    liveNum.textContent = fmt(left);
    ring.style.strokeDashoffset = C * (1 - left / 60);
    liveBar.style.width = `${(left / 60) * 100}%`;
    left = left <= 0 ? 60 : left - 1;
  };
  ring.style.strokeDasharray = C;
  tick();
  if (!reduce) setInterval(tick, 1000);

  /* floating pill */
  const pill = document.getElementById("pill");
  const hero = document.querySelector(".hero");
  const cta = document.getElementById("cta");

  /* nav section links: smooth */
  document.querySelectorAll('a[href^="#"]').forEach((a) => {
    a.addEventListener("click", (e) => {
      const t = document.querySelector(a.getAttribute("href"));
      if (!t) return;
      e.preventDefault();
      scrollTo({ top: t.getBoundingClientRect().top + scrollY - 20, behavior: reduce ? "auto" : "smooth" });
    });
  });

  let ticking = false;
  const frame = () => {
    ticking = false;
    const vh = innerHeight;

    // manifesto
    const mr = man.getBoundingClientRect();
    const mp = clamp((vh * 0.85 - mr.top) / (mr.height + vh * 0.35));
    const lit = Math.round(mp * manSpans.length);
    manSpans.forEach((s, i) => s.classList.toggle("on", i < lit));

    // session
    const sr = session.getBoundingClientRect();
    const sp = clamp(-sr.top / (sr.height - vh));
    setStep(Math.min(3, Math.floor(sp * 4)));

    // background tone
    const t = ease(zone(toLight, 0.9, 0.6)) * (1 - ease(zone(toDark, 0.75, 0.5)));
    root.style.setProperty("--bg", rgb(mix(DARK, LIGHT, t)));
    const inkT = t > 0.5 ? 1 : 0;
    const ink = inkT ? INK_L : INK_D;
    root.style.setProperty("--ink", rgb(ink));
    root.style.setProperty("--ink-2", rgb(ink, 0.6));
    root.style.setProperty("--line", inkT ? "rgba(0,0,0,0.1)" : "rgba(255,255,255,0.1)");
    document.body.style.transition = "color 0.4s";

    // pill
    const hb = hero.getBoundingClientRect().bottom;
    const ct = cta.getBoundingClientRect().top;
    pill.classList.toggle("is-on", hb < vh * 0.3 && ct > vh * 0.6);
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(frame); } };
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", () => { step = -1; onScroll(); });
  frame();
})();
