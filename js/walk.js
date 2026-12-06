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
  function paint(n) {
    if (!pile) return;
    const first = shown < 0;
    if (!first && n === shown) return;
    if (!first && !calm && n < shown && pile.lastElementChild && !pile.lastElementChild.classList.contains("c-cempty")) {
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
    if (!n) pile.append(Object.assign(document.createElement("span"), { className: "c-cstone c-cempty" }));
    for (let k = 0; k < n; k++) pile.append(stone(k));
    if (drop && !calm && pile.lastElementChild) {
      pile.lastElementChild.classList.add("drop");
      pile.classList.remove("land"); void pile.offsetWidth;
      setTimeout(() => pile.classList.add("land"), 560);
    }
    count.textContent = n ? (n === 1 ? "Your first stone" : `${n} stones on your cairn`) : "Your cairn starts here";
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
