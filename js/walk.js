// The "Mark this week walked" button at the bottom of each week's page.
// Only shows for a signed-in member. It's the one place a week gets marked walked.
const box = document.querySelector(".c-walk");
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
  // The twelfth stone: the cairn lights up stone by stone, embers rise, the light opens up
  function boom() {
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      const ac = new AC(), t0 = ac.currentTime + 0.06;
      const out = ac.createGain(); out.gain.value = 0.32;
      const comp = ac.createDynamicsCompressor();
      out.connect(comp); comp.connect(ac.destination);
      const noise = (len) => {
        const b = ac.createBuffer(1, Math.floor(ac.sampleRate * len), ac.sampleRate), d = b.getChannelData(0);
        for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
        const s = ac.createBufferSource(); s.buffer = b; return s;
      };
      const env = (g, t, peak, dec) => { g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(peak, t + 0.006); g.gain.exponentialRampToValueAtTime(0.0001, t + dec); };
      // stone on stone
      const k = noise(0.3), kf = ac.createBiquadFilter(), kg = ac.createGain();
      kf.type = "bandpass"; kf.frequency.value = 420; kf.Q.value = 1.4;
      k.connect(kf); kf.connect(kg); kg.connect(out); env(kg, t0, 0.9, 0.22); k.start(t0); k.stop(t0 + 0.3);
      const th = ac.createOscillator(), tg = ac.createGain();
      th.frequency.setValueAtTime(150, t0); th.frequency.exponentialRampToValueAtTime(70, t0 + 0.18);
      th.connect(tg); tg.connect(out); env(tg, t0, 0.8, 0.3); th.start(t0); th.stop(t0 + 0.35);
      // low drum as the ring opens
      const t1 = t0 + 0.74;
      const dr = ac.createOscillator(), dg = ac.createGain();
      dr.frequency.setValueAtTime(82, t1); dr.frequency.exponentialRampToValueAtTime(44, t1 + 0.5);
      dr.connect(dg); dg.connect(out); env(dg, t1, 1.0, 2.6); dr.start(t1); dr.stop(t1 + 2.7);
      const sk = noise(0.4), sf = ac.createBiquadFilter(), sg = ac.createGain();
      sf.type = "lowpass"; sf.frequency.value = 260;
      sk.connect(sf); sf.connect(sg); sg.connect(out); env(sg, t1, 0.5, 0.35); sk.start(t1); sk.stop(t1 + 0.4);
      setTimeout(() => ac.close && ac.close(), 4000);
    } catch (e) {}
  }
  function celebrate() {
    boom();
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
    if (drop && n >= 12) setTimeout(celebrate, 560);
    pile.classList.toggle("whole", n >= 12);
    count.classList.toggle("whole", n >= 12);
    count.textContent = n >= 12 ? "Twelve stones. You walked the whole path." : n ? (n === 1 ? "Your first stone" : `${n} stones on your cairn`) : "Your cairn starts here";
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
