// The "Mark this week walked" button at the bottom of each week's page.
// Only shows for a signed-in member. It's the one place a week gets marked walked.
const box = document.querySelector(".c-walk");
const TOTAL = +((box && box.dataset.total) || 10);
let member = false;
try { member = localStorage.getItem("cairnMember") === "1"; } catch (e) {}
if (box && member) {
  const v = new URL(import.meta.url).searchParams.get("v") || "";
  const [{ initializeApp }, { getAuth, onAuthStateChanged }, fs, { firebaseConfig }] = await Promise.all([
    import("https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js"),
    import("https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js"),
    import("https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js"),
    import("./firebase-config.js?v=" + v)
  ]);
  const { getFirestore, doc, onSnapshot, updateDoc, setDoc, deleteField } = fs;
  const app = initializeApp(firebaseConfig);
  const auth = getAuth(app), db = getFirestore(app);
  const week = box.dataset.week;
  const btn = box.querySelector(".c-walk-btn"), label = box.querySelector(".c-walk-label"), msg = box.querySelector(".c-walk-msg");
  let walked = false;
  const pile = box.querySelector(".c-cairn"), count = box.querySelector(".c-cairn-n");
  const tones = ["#8E9A78", "#B9B19F", "#6F7A68", "#A89C86", "#7E8C80", "#C9B48E"];
  const lean = [0, -5, 4, -3, 6, -4, 2, -6, 5, -2, 3, -4, 1, -3, 4, -1, 2, -2, 1, 0];
  const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let shown = -1;
  function stone(k) {
    const w = Math.max(30, 92 - k * 5), ht = Math.max(11, 22 - k * .7);
    const el = document.createElement("span");
    el.className = "c-cstone";
    el.style.cssText = `width:${w}px;height:${ht}px;background:${tones[k % tones.length]};--x:${lean[k % lean.length]}px;--r:${(k % 2 ? -1 : 1) * (2 + k % 3)}deg`;
    return el;
  }
  // The last stone: the cairn lights up stone by stone, embers rise, the light opens up
  function sfx(n, ctx) {
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!ctx && !AC) return;
      const ac = ctx || new AC();
      const out = ac.createGain(); out.gain.value = n >= TOTAL ? 0.5 : 0.17;
      const comp = ac.createDynamicsCompressor();
      out.connect(comp); comp.connect(ac.destination);
      const noise = (len) => {
        const b = ac.createBuffer(1, Math.floor(ac.sampleRate * len), ac.sampleRate), d = b.getChannelData(0);
        for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
        const s = ac.createBufferSource(); s.buffer = b; return s;
      };
      const env = (g, t, peak, dec, att = 0.002) => { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + att); g.gain.exponentialRampToValueAtTime(0.0001, t + dec); };
      const hiss = (t, type, freq, q, peak, dec, dest = out) => {
        const k = noise(dec + 0.05), f = ac.createBiquadFilter(), g = ac.createGain();
        f.type = type; f.frequency.value = freq; if (q) f.Q.value = q;
        k.connect(f); f.connect(g); g.connect(dest); env(g, t, peak, dec); k.start(t); k.stop(t + dec + 0.05);
      };
      const tone = (t, f0, f1, glide, peak, dec, dest = out, att) => {
        const o = ac.createOscillator(), g = ac.createGain();
        o.frequency.setValueAtTime(f0, t); if (f1 !== f0) o.frequency.exponentialRampToValueAtTime(f1, t + glide);
        o.connect(g); g.connect(dest); env(g, t, peak, dec, att); o.start(t); o.stop(t + dec + 0.05);
      };
      // a little room, so things ring out instead of stopping dead
      const room = (secs, wet) => {
        const c = ac.createConvolver(), len = Math.floor(ac.sampleRate * secs);
        const ir = ac.createBuffer(2, len, ac.sampleRate);
        for (let ch = 0; ch < 2; ch++) { const d = ir.getChannelData(ch); for (let i = 0; i < len; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / len, 3.2); }
        c.buffer = ir; const g = ac.createGain(); g.gain.value = wet; c.connect(g); g.connect(out); return c;
      };
      const bus = ac.createGain(); bus.connect(out); bus.connect(room(n >= TOTAL ? 3.4 : 0.9, n >= TOTAL ? 0.32 : 0.14));
      // the stone hits, bounces once, and settles (matches the drop animation: contact at 70% and 100% of .62s)
      const now = ac.currentTime, soft = n >= TOTAL ? 0.34 : 1, hits = [[now + 0.434, soft], [now + 0.62, 0.38 * soft]];
      if (n === 1) {
        // first stone, landing on earth: dull thud and a little grit
        hits.forEach(([t, v]) => {
          tone(t, 95, 48, 0.2, 0.95 * v, 0.3, bus);
          hiss(t, "lowpass", 260, 0, 0.9 * v, 0.22, bus);
          hiss(t + 0.01, "highpass", 2600, 0, 0.08 * v, 0.08, bus);
        });
      } else {
        // stone on stone: a tiny burst of grit rung through a few uneven resonances,
        // re-rolled every hit so no two clacks are the same, with a little chatter as the faces settle
        const r = 1 + (Math.min(n, TOTAL) - 2) * 0.018, rnd = (lo, hi) => lo + Math.random() * (hi - lo);
        const strike = (t, v, base) => {
          const ex = noise(0.012), eg = ac.createGain();
          ex.connect(eg); env(eg, t, 1, 0.006, 0.0005); ex.start(t); ex.stop(t + 0.012);
          [1, 1.47, 2.09, 2.56, 3.18, 3.9, 4.7].forEach((m, i) => {
            const f = ac.createBiquadFilter(), g = ac.createGain();
            f.type = "bandpass"; f.frequency.value = base * m * rnd(0.94, 1.06); f.Q.value = rnd(16, 34);
            g.gain.value = v * rnd(0.5, 1) * 42 / (1 + i * 0.35);
            eg.connect(f); f.connect(g); g.connect(bus);
          });
          const body = ac.createBiquadFilter(), bg = ac.createGain();
          body.type = "bandpass"; body.frequency.value = rnd(170, 280); body.Q.value = 3.5; bg.gain.value = v * 16;
          eg.connect(body); body.connect(bg); bg.connect(bus);
          hiss(t, "highpass", 3800, 0, 0.12 * v, 0.008, bus);
        };
        hits.forEach(([t, v], k) => {
          const base = rnd(560, 820) * r * (k ? 1.05 : 1);
          strike(t, v, base);
          const chatter = k ? 1 : 1 + Math.floor(Math.random() * 2);
          for (let c = 1; c <= chatter; c++) strike(t + rnd(0.004, 0.016) * c, v * rnd(0.12, 0.3), base * rnd(0.97, 1.03));
        });
      }
      if (n >= TOTAL) {
        // frame drum struck with a soft mallet: uneven membrane modes, slow fade, room tail
        const t1 = ac.currentTime + 1.36, f = 66;
        hiss(t1, "lowpass", 380, 0, 0.5, 0.09, bus);
        [[1, .85, 3.6], [1.59, .32, 1.9], [2.14, .2, 1.3], [2.3, .14, 1.1], [2.65, .1, .8], [2.92, .07, .6]].forEach(([m, a, d], i) => {
          tone(t1, f * m * 1.025, f * m, 0.12, a, d, bus, 0.004);
          if (i === 0) tone(t1, f * 1.004, f * 1.004, 0, a * .35, d * .9, bus, 0.004);
        });
      }
      if (!ctx) setTimeout(() => ac.close && ac.close(), n >= TOTAL ? 6000 : 1500);
    } catch (e) {}
  }
  function celebrate() {
    if (navigator.vibrate) try { navigator.vibrate([18, 60, 18, 60, 40]); } catch (e) {}
    if (calm) return;
    pile.classList.remove("lit"); void pile.offsetWidth; pile.classList.add("lit");
    [...pile.children].forEach((el, i) => el.style.setProperty("--i", i));
    const fx = document.createElement("div");
    fx.className = "c-fx";
    const r = pile.getBoundingClientRect(), b = box.getBoundingClientRect();
    fx.style.left = (r.left - b.left + r.width / 2) + "px";
    fx.style.top = (r.top - b.top + r.height / 2) + "px";
    fx.append(Object.assign(document.createElement("span"), { className: "c-fx-ring" }), Object.assign(document.createElement("span"), { className: "c-fx-ring two" }));
    for (let k = 0; k < 46; k++) {
      const e = document.createElement("span");
      e.className = "c-ember";
      const ang = Math.random() * Math.PI * 2, dist = 90 + Math.random() * 260;
      e.style.cssText = `--dx:${Math.cos(ang) * dist * .9}px;--dy:${-Math.abs(Math.sin(ang)) * dist - 60 - Math.random() * 140}px;--s:${3 + Math.random() * 5}px;--d:${1.4 + Math.random() * 1.4}s;--w:${.9 + Math.random() * .9}s;animation-delay:${.9 + Math.random() * .5}s`;
      fx.append(e);
    }
    box.append(fx);
    setTimeout(() => fx.remove(), 4600);
  }
  function paint(n) {
    if (!pile) return;
    const first = shown < 0;
    if (!first && n === shown) return;
    if (!first && !calm && n < shown && pile.lastElementChild) {
      const top = pile.lastElementChild;
      top.classList.add("lift");
      shown = n;
      setTimeout(() => paint2(n, false), 520);
      return;
    }
    paint2(n, !first && n > shown);
    shown = n;
  }
  function paint2(n, drop) {
    pile.textContent = "";
    for (let k = 0; k < n; k++) pile.append(stone(k));
    if (drop && !calm && pile.lastElementChild) {
      pile.lastElementChild.classList.add("drop");
      pile.classList.remove("land"); void pile.offsetWidth;
      setTimeout(() => pile.classList.add("land"), 560);
    }
    if (drop) sfx(n);
    if (drop && n >= TOTAL) setTimeout(celebrate, 560);
    // Each stone before the last glows a little brighter: faint at 1, a real flare by TOTAL - 1
    pile.style.setProperty("--g", n >= TOTAL || n < 1 ? 0 : (0.08 + 0.82 * (n - 1) / Math.max(1, TOTAL - 2)).toFixed(3));
    pile.classList.toggle("whole", n >= TOTAL);
    count.classList.toggle("whole", n >= TOTAL);
    count.textContent = n >= TOTAL ? "Ten stones. You walked the whole path." : n ? (n === 1 ? "Your first stone" : `${n} stones on your cairn`) : "Your cairn starts here";
  }
  onAuthStateChanged(auth, user => {
    if (!user) return;
    let gid = "founding";
    try { gid = localStorage.getItem("cairnGroup") || "founding"; } catch (e) {}
    const ref = doc(db, "groups", gid, "trail", user.uid);
    onSnapshot(ref, d => {
      const map = (d.exists() && d.data().walked) || {};
      walked = !!map[week];
      paint(Object.keys(map).filter(k => map[k]).length);
      btn.classList.toggle("on", walked);
      btn.setAttribute("aria-pressed", walked ? "true" : "false");
      label.textContent = walked ? "Week walked" : "Mark this week walked";
      msg.textContent = walked ? "Your stone's on the trail. Tap again if you want to take it back." : "";
      box.hidden = false;
    }, () => {});
    btn.addEventListener("click", async () => {
      btn.disabled = true;
      try { await updateDoc(ref, { [`walked.${week}`]: walked ? deleteField() : true }); }
      catch (e) {
        if (walked) msg.textContent = "That didn't go through. Try again in a moment.";
        else { try { await setDoc(ref, { walked: { [week]: true } }, { merge: true }); } catch (x) { msg.textContent = "That didn't go through. Try again in a moment."; } }
      }
      btn.disabled = false;
    });
  });
}
