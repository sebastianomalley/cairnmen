// Cairn end-of-trail survey. Anonymous: no sign in, nothing that identifies who sent it.
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js";
import { getFirestore, collection, addDoc } from "https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js";
const { firebaseConfig } = await import("./firebase-config.js?v=" + (new URL(import.meta.url).searchParams.get("v") || Date.now()));
const db = getFirestore(initializeApp(firebaseConfig));

const form = document.getElementById("sv-form");
const done = document.querySelector(".sv-done");
const err = document.querySelector(".sv-err");
const promise = document.querySelector(".sv-promise");
const rates = {};

const showDone = () => { form.hidden = true; promise.hidden = true; done.hidden = false; };
try { if (localStorage.getItem("cairnSurvey")) showDone(); } catch (e) {}

// Stone and pip ratings. Tap the same one again to clear it.
document.querySelectorAll(".sv-rate").forEach(q => {
  const name = q.dataset.name;
  const btns = q.querySelectorAll("[data-v]");
  const paint = () => btns.forEach(b => {
    const v = +b.dataset.v, cur = rates[name];
    b.classList.toggle("on", cur != null && (v === 0 ? cur === 0 : cur > 0 && v <= cur));
    b.setAttribute("aria-pressed", cur === v ? "true" : "false");
  });
  btns.forEach(b => b.addEventListener("click", () => {
    const v = +b.dataset.v;
    if (rates[name] === v) delete rates[name]; else rates[name] = v;
    paint();
  }));
});

form.addEventListener("submit", async e => {
  e.preventDefault();
  const f = new FormData(form);
  const many = k => f.getAll(k).map(Number).filter(n => n >= 1 && n <= 12);
  const one = k => (f.get(k) || "");
  const txt = k => (f.get(k) || "").toString().trim().slice(0, 3000);
  const data = {
    group: (new URLSearchParams(location.search).get("g") || "").replace(/[^\w-]/g, "").slice(0, 40),
    overall: rates.overall || 0,
    parts: { gatherings: rates.gatherings ?? -1, workbook: rates.workbook ?? -1, pages: rates.pages ?? -1, basecamp: rates.basecamp ?? -1 },
    stayed: many("stayed"), missed: many("missed"),
    length: one("length"), meeting: one("meeting"), size: one("size"),
    next: f.getAll("next").slice(0, 4), friend: one("friend"),
    got: txt("got"), worked: txt("worked"), change: txt("change"), host: txt("host"), note: txt("note"),
    share: f.get("share") === "1"
  };
  const empty = !data.overall && Object.values(data.parts).every(v => v < 0) && !data.stayed.length && !data.missed.length
    && !data.length && !data.meeting && !data.size && !data.next.length && !data.friend
    && !data.got && !data.worked && !data.change && !data.host && !data.note;
  if (empty) { err.textContent = "Answer at least one question and it's good to go."; return; }
  const btn = form.querySelector(".sv-btn");
  btn.disabled = true; btn.textContent = "Laying it…"; err.textContent = "";
  try {
    await addDoc(collection(db, "feedback"), data);
    try { localStorage.setItem("cairnSurvey", "1"); } catch (x) {}
    showDone(); scrollTo({ top: 0, behavior: "smooth" });
  } catch (x) {
    btn.disabled = false; btn.textContent = "Lay my stone";
    err.textContent = "That didn't go through. Check your connection and try again.";
  }
});
