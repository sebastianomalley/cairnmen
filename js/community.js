// Cairn community: members-only spaces, posts, comments, reactions,
// direct messages and group chats. Runs on Firebase's free plan.
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.12.2/firebase-app.js";
import {
  getAuth, onAuthStateChanged, GoogleAuthProvider, signInWithPopup,
  createUserWithEmailAndPassword, signInWithEmailAndPassword, sendPasswordResetEmail,
  sendEmailVerification, signOut
} from "https://www.gstatic.com/firebasejs/10.12.2/firebase-auth.js";
import {
  getFirestore, doc, getDoc, setDoc, updateDoc, deleteDoc, addDoc, collection, query,
  where, orderBy, limit, onSnapshot, serverTimestamp, deleteField, getDocs, arrayRemove, arrayUnion, writeBatch
} from "https://www.gstatic.com/firebasejs/10.12.2/firebase-firestore.js";
const { firebaseConfig, ADMINS, EMAILJS } = await import("./firebase-config.js?v=" + (new URL(import.meta.url).searchParams.get("v") || Date.now()));

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const db = getFirestore(app);
// Every group has its own private copy of everything, under groups/{id}/...
const gdoc = (...p) => doc(db, "groups", S.gid, ...p);
const gcol = (...p) => collection(db, "groups", S.gid, ...p);

const root = document.getElementById("cm-app");
// The weeks as they are today. A finished group swaps in the edition it walked (see loadEdition).
const CURRENT_SPACES = JSON.parse(root.dataset.spaces || "[]");
const EDITION = root.dataset.edition || "";
let SPACES = CURRENT_SPACES;
const START = root.dataset.start || "";
const HOME = root.dataset.home || "../";
const EMOJI = ["🙏", "❤️", "👍", "🔥", "😂", "😢"];

// ---------------------------------------------------------------- state
const S = {
  user: null, admin: false, profile: null,
  profiles: {}, chats: [], view: null,
  unsubs: [], viewUnsubs: [], openComments: new Set(),
  openThrough: 1,
  surveyOpen: false, nudgeAt: 0, surveyDone: false, doneLoaded: false,
  // Groups: each one is private. gid is the one he's looking at; groups are the ones he can open.
  gid: null, groups: [], group: {},
  saved: {}, reports: [],
  // The weeks he's marked walked. Only he and Jason can see this.
  walked: {}
};

// ---------------------------------------------------------------- tiny DOM helper (text only, never innerHTML)
function h(tag, attrs = {}, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === "class") el.className = v;
    else if (k.startsWith("on")) el.addEventListener(k.slice(2), v);
    else if (k === "text") el.textContent = v;
    else el.setAttribute(k, v === true ? "" : v);
  }
  for (const kid of kids.flat()) {
    if (kid == null || kid === false) continue;
    el.append(kid instanceof Node ? kid : document.createTextNode(String(kid)));
  }
  return el;
}
// Google's standard multicolor "G", drawn inline so it always looks right
function googleG() {
  const NS = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 48 48"); svg.setAttribute("width", "20"); svg.setAttribute("height", "20"); svg.setAttribute("aria-hidden", "true");
  [["#EA4335", "M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"],
   ["#4285F4", "M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"],
   ["#FBBC05", "M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"],
   ["#34A853", "M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"]
  ].forEach(([fill, d]) => { const p = document.createElementNS(NS, "path"); p.setAttribute("fill", fill); p.setAttribute("d", d); svg.append(p); });
  return svg;
}
const clear = el => { while (el.firstChild) el.firstChild.remove(); return el; };
const put = (el, ...kids) => { clear(el); el.append(...kids.flat(9).filter(k => k != null && k !== false)); return el; };

function linkify(text) {
  const frag = document.createDocumentFragment();
  // Full links, www. links, and plain domains like cairnmen.com all become safe https links
  const re = /((?:https?:\/\/|www\.)[^\s<>"']+|\b[a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:com|org|net|io|co|us|edu|gov|app|me|ly|tv|fm|info|biz|uk|ca|ai)\b(?:\/[^\s<>"']*)?)/gi;
  let last = 0, m;
  while ((m = re.exec(text))) {
    let url = m[1].replace(/[.,!?)\]]+$/, "");
    if (!/^(https?:\/\/|www\.)/i.test(url) && /[@\w.-]/.test(text.charAt(m.index - 1) || " ") && text.charAt(m.index - 1) !== "") continue; // part of an email or a word
    if (m.index > last) frag.append(text.slice(last, m.index));
    const href = /^https?:\/\//i.test(url) ? url.replace(/^http:\/\//i, "https://") : "https://" + url;
    frag.append(h("a", { href, target: "_blank", rel: "noopener noreferrer nofollow" }, url.replace(/^https?:\/\//i, "").replace(/\/$/, "")));
    last = m.index + url.length;
  }
  if (last < text.length) frag.append(text.slice(last));
  return frag;
}

function when(ts) {
  const d = ts && ts.toDate ? ts.toDate() : new Date();
  const s = (Date.now() - d.getTime()) / 1000;
  if (s < 60) return "just now";
  if (s < 3600) return Math.floor(s / 60) + "m";
  if (s < 86400) return Math.floor(s / 3600) + "h";
  if (s < 604800) return Math.floor(s / 86400) + "d";
  return d.toLocaleDateString(undefined, { month: "short", day: "numeric" });
}
const when_ = ts => { const d = ts && ts.toDate ? ts.toDate() : new Date(); return d.toLocaleDateString(undefined, { month: "short", day: "numeric" }); };
const tsMs = ts => (ts && ts.toMillis ? ts.toMillis() : Date.now());
const nameOf = uid => (S.profiles[uid] && S.profiles[uid].name) || "A member";

function avatar(uid, size = 40) {
  const p = S.profiles[uid] || (S.user && uid === S.user.uid ? S.profile : null) || {};
  const box = h("span", { class: "cm-av", style: `--s:${size}px` });
  if (p.photo && /^data:image\//.test(p.photo)) box.append(h("img", { src: p.photo, alt: "" }));
  else box.append((p.name || "?").trim().charAt(0).toUpperCase());
  return box;
}

function toast(msg) {
  const t = h("div", { class: "cm-toast", role: "status" }, msg);
  document.body.append(t);
  setTimeout(() => t.classList.add("out"), 2600);
  setTimeout(() => t.remove(), 3200);
}

// Shrink a photo so it fits the free database comfortably
function compress(file, maxDim, maxChars = 600000) {
  return new Promise((resolve, reject) => {
    if (!file || !/^image\//.test(file.type)) return reject(new Error("That file isn't a photo."));
    const img = new Image();
    const url = URL.createObjectURL(file);
    img.onload = () => {
      let { width: w, height: hgt } = img;
      const scale = Math.min(1, maxDim / Math.max(w, hgt));
      w = Math.round(w * scale); hgt = Math.round(hgt * scale);
      const c = document.createElement("canvas");
      c.width = w; c.height = hgt;
      c.getContext("2d").drawImage(img, 0, 0, w, hgt);
      URL.revokeObjectURL(url);
      let q = 0.8, out = c.toDataURL("image/jpeg", q);
      while (out.length > maxChars && q > 0.35) { q -= 0.1; out = c.toDataURL("image/jpeg", q); }
      if (out.length > maxChars) return reject(new Error("That photo is too large. Try a smaller one."));
      resolve(out);
    };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error("Couldn't read that photo.")); };
    img.src = url;
  });
}

const svgIcon = d => { const s = document.createElementNS("http://www.w3.org/2000/svg", "svg"); s.setAttribute("viewBox", "0 0 24 24"); s.setAttribute("width", "20"); s.setAttribute("height", "20"); s.setAttribute("aria-hidden", "true"); s.innerHTML = d; return s; };
const ICON_CAM = '<path d="M4 8h3l2-2.5h6L17 8h3v11H4z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/><circle cx="12" cy="13.2" r="3.4" fill="none" stroke="currentColor" stroke-width="1.6"/>';
const ICON_TALK = '<path d="M4.5 6.8c0-1.3 1-2.3 2.3-2.3h10.4c1.3 0 2.3 1 2.3 2.3v6.6c0 1.3-1 2.3-2.3 2.3H11l-4.2 3.3v-3.3h0c-1.3 0-2.3-1-2.3-2.3z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>';
// The comment count beside the reactions, the same everywhere
function paintTalk(btn, count, open) {
  put(btn, svgIcon(ICON_TALK), h("span", {}, open ? "Hide" : count ? String(count) : "Comment"));
  btn.setAttribute("aria-label", open ? "Hide comments" : count ? `${count} comment${count > 1 ? "s" : ""}` : "Add a comment");
  btn.classList.toggle("open", !!open);
}
const ICON_SMILE = '<circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M8.5 14.2c.9 1.3 2.1 2 3.5 2s2.6-.7 3.5-2" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/><circle cx="9.3" cy="10" r="1.1" fill="currentColor"/><circle cx="14.7" cy="10" r="1.1" fill="currentColor"/>';
function photoPicker(onPick, label) {
  const input = h("input", { type: "file", accept: "image/*", class: "cm-hide" });
  const btn = label
    ? h("button", { type: "button", class: "cm-ghost", onclick: () => input.click() }, label)
    : h("button", { type: "button", class: "cm-ghost cm-icon-btn", "aria-label": "Add a photo", title: "Add a photo", onclick: () => input.click() });
  if (!label) btn.append(svgIcon(ICON_CAM));
  input.addEventListener("change", () => { if (input.files[0]) onPick(input.files[0]); input.value = ""; });
  return h("span", {}, btn, input);
}

function niceError(e) {
  const c = (e && e.code) || "";
  if (c.includes("invalid-credential") || c.includes("wrong-password") || c.includes("user-not-found")) return "That email and password don't match. Try again, or reset your password.";
  if (c.includes("email-already-in-use")) return "There's already an account with that email. Try signing in instead.";
  if (c.includes("weak-password")) return "Use at least 6 characters for your password.";
  if (c.includes("invalid-email")) return "That email doesn't look right.";
  if (c.includes("popup-closed")) return "Sign-in window closed before finishing.";
  if (c.includes("popup-blocked")) return "Your browser blocked the sign-in window. Allow pop-ups and try again.";
  if (c.includes("too-many-requests")) return "Too many tries. Wait a minute and try again.";
  if (c.includes("permission-denied")) return "You don't have access to do that.";
  return (e && e.message) || "Something went wrong. Try again.";
}

// ---------------------------------------------------------------- listeners
function stopView() { S.viewUnsubs.forEach(u => u()); S.viewUnsubs = []; }
function stopAll() { stopView(); S.unsubs.forEach(u => u()); S.unsubs = []; }

// ---------------------------------------------------------------- spaces + release
async function setOpen(n) {
  try { await setDoc(gdoc(), { openThrough: n, updatedAt: serverTimestamp() }, { merge: true }); toast(n ? `Open through Week ${String(n).padStart(2, "0")} ✓` : "All weeks closed"); }
  catch (x) { toast(niceError(x)); }
}

function weekNow() {
  // A finished group keeps every week open for good
  return S.group.finishedAt ? 99 : S.openThrough;
}
function weekByDate() {
  if (!START) return 99;
  const d = (Date.now() - new Date(START + "T00:00:00").getTime()) / 86400000;
  return d < 0 ? 0 : Math.floor(d / 7) + 1;
}
// Finished groups are pinned to their edition: same weeks, readings and books they had.
const pinned = () => !!(S.group.finishedAt && S.group.edition && S.group.edition !== EDITION);
const weekHref = id => pinned() ? `${HOME}e/${S.group.edition}/w/${id}/` : `${HOME}w/${id}/`;
let edLoaded = "";
async function loadEdition() {
  const want = pinned() ? S.group.edition : "";
  if (want === edLoaded) return false;
  edLoaded = want;
  if (!want) { SPACES = CURRENT_SPACES; return true; }
  try {
    const r = await fetch(`${HOME}e/${want}/spaces.json`);
    if (!r.ok) throw new Error(r.status);
    SPACES = await r.json();
  } catch (e) { SPACES = CURRENT_SPACES; }
  return true;
}
const spaceOpen = s => !s.week || s.week <= weekNow() || S.admin;

// ---------------------------------------------------------------- AUTH SCREENS
function gate(on) { document.body.classList.toggle("cm-gate", on); }
function screen(...kids) {
  gate(true);
  put(root, h("div", { class: "cm-gate-mark", "aria-hidden": "true" }, h("img", { src: HOME + "img/cairn-men-logo-cream.svg", alt: "" })),
    h("div", { class: "cm-card" }, ...kids));
}

function renderSignIn(mode, err = "") {
  stopAll();
  const welcome = location.hash === "#welcome";
  const inv = location.hash.startsWith("#invite=") ? decodeURIComponent(location.hash.slice(8)) : "";
  const invGmail = /@(gmail|googlemail)\.com$/i.test(inv);
  if (!mode) mode = inv && !invGmail ? "up" : "in";
  const email = h("input", { type: "email", autocomplete: "email", placeholder: "Email", required: true, value: inv || null });
  const pass = h("input", { type: "password", autocomplete: mode === "up" ? "new-password" : "current-password", placeholder: "Password", required: true, minlength: 6 });
  const msg = h("p", { class: "cm-err", role: "alert" }, err);
  const form = h("form", {
    class: "cm-form", onsubmit: async e => {
      e.preventDefault(); msg.textContent = "";
      try {
        if (mode === "up") {
          const cred = await createUserWithEmailAndPassword(auth, email.value.trim(), pass.value);
          await sendEmailVerification(cred.user, { url: location.href.split("#")[0] });
        } else {
          await signInWithEmailAndPassword(auth, email.value.trim(), pass.value);
        }
      } catch (x) { msg.textContent = niceError(x); }
    }
  }, email, pass, h("button", { class: "cm-btn", type: "submit" }, mode === "up" ? "Create account" : "Sign in"));

  screen(
    h("p", { class: "eyebrow" }, inv || welcome ? "You're invited" : "Members only"),
    h("h1", {}, "Welcome ", h("em", {}, "in.")),
    h("p", { class: "cm-lead" }, inv
      ? (invGmail ? `Glad you're here. Since ${inv} is a Gmail address, just tap Continue with Google.` : `Glad you're here. Create an account with ${inv} and pick a password. You'll get a quick email to confirm it's you.`)
      : welcome ? "Glad you're here. If your invite went to a Gmail address, tap Continue with Google. Otherwise, tap New here? Create an account below and use the email your invite went to."
      : "This is the private space for men in a Cairn group. Sign in with the email you used to join."),
    h("button", {
      class: "cm-btn cm-google", type: "button", onclick: async () => {
        msg.textContent = "";
        try { const gp = new GoogleAuthProvider(); gp.setCustomParameters({ prompt: "select_account" }); await signInWithPopup(auth, gp); } catch (x) { msg.textContent = niceError(x); }
      }
    }, googleG(), h("span", {}, "Continue with Google")),
    h("div", { class: "cm-or" }, h("span", {}, "or")),
    form, msg,
    h("p", { class: "cm-small" },
      mode === "up"
        ? h("button", { class: "cm-link", type: "button", onclick: () => renderSignIn("in") }, "Already have an account? Sign in")
        : h("button", { class: "cm-link", type: "button", onclick: () => renderSignIn("up") }, "New here? Create an account")),
    mode === "in" ? h("p", { class: "cm-small" }, h("button", {
      class: "cm-link", type: "button", onclick: async () => {
        if (!email.value.trim()) { msg.textContent = "Type your email above first, then tap this again."; return; }
        try { await sendPasswordResetEmail(auth, email.value.trim()); msg.textContent = "Check your email for a link to reset your password."; }
        catch (x) { msg.textContent = niceError(x); }
      }
    }, "Forgot your password?")) : null,
    h("div", { class: "cm-visit" },
      h("p", {}, "Not in a group yet?"),
      h("a", { href: HOME + "path/" }, "See what Cairn is about"), " · ",
      h("a", { href: HOME + "join/" }, "Join the next group"))
  );
}

function renderVerify(user) {
  const msg = h("p", { class: "cm-err", role: "status" });
  screen(
    h("p", { class: "eyebrow" }, "One more step"),
    h("h1", {}, "Check your ", h("em", {}, "email.")),
    h("p", { class: "cm-lead" }, `We sent a link to ${user.email}. Tap it to confirm it's you, then come back here.`),
    h("button", {
      class: "cm-btn", onclick: async () => {
        await user.reload(); await user.getIdToken(true);
        if (auth.currentUser.emailVerified) boot(auth.currentUser);
        else msg.textContent = "Not confirmed yet. It can take a minute, and check your spam folder.";
      }
    }, "I've confirmed it"),
    h("p", { class: "cm-small" }, h("button", {
      class: "cm-link", onclick: async () => {
        try { await sendEmailVerification(user, { url: location.href.split("#")[0] }); msg.textContent = "Sent again."; }
        catch (x) { msg.textContent = niceError(x); }
      }
    }, "Send the link again"), " · ", h("button", { class: "cm-link", onclick: () => signOut(auth) }, "Sign out")),
    msg
  );
}

function renderNotMember(user) {
  screen(
    h("p", { class: "eyebrow" }, "Almost there"),
    h("h1", {}, "You're not on the ", h("em", {}, "list yet.")),
    h("p", { class: "cm-lead" }, `You're signed in as ${user.email}, but that email hasn't been added to a group yet. If you've joined a Cairn group, reach out to Jason and he'll add you. If you used a different email to join, sign out and use that one.`),
    h("a", { class: "cm-btn", href: HOME + "join/" }, "Join a group"),
    h("p", { class: "cm-small" }, h("button", { class: "cm-link", onclick: () => signOut(auth) }, "Sign out"))
  );
}

function renderProfileForm(first) {
  const p = S.profile || {};
  let photo = p.photo || null;
  const name = h("input", { type: "text", maxlength: 60, placeholder: "Your first name, or what the guys call you", value: p.name || (S.user.displayName || "").split(" ")[0] || "" });
  const bio = h("textarea", { maxlength: 300, rows: 3, placeholder: "A line about you. Where you're from, what you're into, what brought you here." });
  bio.value = p.bio || "";
  const prev = h("span", { class: "cm-av", style: "--s:84px" });
  const showPrev = () => { clear(prev); if (photo) prev.append(h("img", { src: photo, alt: "" })); else prev.append((name.value || "?").charAt(0).toUpperCase()); };
  showPrev(); name.addEventListener("input", showPrev);
  const msg = h("p", { class: "cm-err", role: "alert" });
  const save = h("button", {
    class: "cm-btn", onclick: async () => {
      if (!name.value.trim()) { msg.textContent = "Add a name so the guys know who you are."; return; }
      save.disabled = true;
      try {
        const data = { name: name.value.trim(), bio: bio.value.trim(), photo: photo || null, updatedAt: serverTimestamp() };
        if (first) data.joinedAt = serverTimestamp();
        await setDoc(gdoc("profiles", S.user.uid), data, { merge: true });
        if (!first) {
          const { joinedAt, ...same } = data;
          await Promise.all(S.groups.filter(g => g.id !== S.gid).map(g =>
            getDoc(doc(db, "groups", g.id, "profiles", S.user.uid)).then(d => d.exists() ? setDoc(d.ref, same, { merge: true }) : null).catch(() => null)));
        }
        S.profile = { ...p, ...data };
        if (first) { startApp(); history.replaceState(null, "", location.pathname + "#s=general"); render(); } else { toast("Saved"); render(); }
      } catch (x) { msg.textContent = niceError(x); save.disabled = false; }
    }
  }, first ? "Let's go" : "Save");
  const box = h("div", { class: "cm-card" },
    h("p", { class: "eyebrow" }, first ? "Welcome" : "Your profile"),
    h("h1", {}, first ? "A little " : "How the guys ", h("em", {}, first ? "about you." : "see you.")),
    h("div", { class: "cm-prof-photo" }, prev, photoPicker(async f => {
      try { photo = await compress(f, 320, 120000); showPrev(); } catch (x) { msg.textContent = x.message; }
    }, photo ? "Change photo" : "Add a photo"), photo ? h("button", { class: "cm-ghost", type: "button", onclick: () => { photo = null; showPrev(); } }, "Remove") : null),
    h("label", { class: "cm-label" }, "Name", name),
    h("label", { class: "cm-label" }, "About you", bio),
    save, msg,
    first ? null : h("div", { class: "cm-note" },
      h("p", {}, h("b", {}, "About privacy. "), "Everything here is private to your group. Posts and comments are only visible to the men in your group, and direct messages and group chats only to the men in them. Like any online service, Jason holds the account behind it, so treat it like a trusted room, not a vault.")),
    first ? null : h("div", { class: "cm-signout" },
      h("span", {}, "Signed in as ", h("b", {}, S.user.email || "")),
      h("button", { class: "cm-ghost", onclick: () => signOut(auth) }, "Sign out"))
  );
  return box;
}

// ---------------------------------------------------------------- BOOT
onAuthStateChanged(auth, user => {
  stopAll();
  S.user = user; S.profile = null; S.profiles = {}; S.chats = [];
  if (!user) { try { localStorage.removeItem("cairnMember"); localStorage.removeItem("cairnHost"); sessionStorage.removeItem("cairnOpened"); } catch (e) {} quick = false; return renderSignIn(); }
  boot(user);
});

// Three stones settle into a stack while the door opens
// Let the three stones finish stacking before the app appears (about 2.5s, never longer)
// The stones in the page start stacking as soon as it loads, so count from then.
let loaderAt = 0;
const STACK_MS = 2500;
// Coming back from a week page (same visit)? Skip the stones and go straight in.
let quick = false; try { quick = sessionStorage.getItem("cairnOpened") === "1"; } catch (e) {}
const settle = () => new Promise(res => setTimeout(res, quick ? 0 : Math.max(0, STACK_MS - (performance.now() - loaderAt))));
const loader = () => { loaderAt = performance.now(); return h("div", { class: "cm-loading", role: "status" },
  h("div", { class: "cm-load-stones", "aria-hidden": "true" }, h("span"), h("span"), h("span")),
  h("p", {}, "Opening the door")); };

// Keep the stones that are already stacking. Only start a fresh stack if something else is on screen.
const showLoader = () => {
  const cur = root.firstElementChild;
  if (cur && root.children.length === 1 && cur.classList.contains("cm-loading")) return;
  put(root, loader());
};

async function boot(user) {
  gate(true); showLoader();
  const email = (user.email || "").toLowerCase();
  S.admin = ADMINS.includes(email);
  if (!user.emailVerified) return renderVerify(user);

  // Which groups can he open? Jason sees every group. Everyone else, the ones he's been added to.
  let ids = [];
  if (S.admin) {
    try { await moveIntoFounding(); } catch (e) { console.warn("Founding move", e); }
    try { S.groups = (await getDocs(collection(db, "groups"))).docs.map(d => ({ id: d.id, ...d.data() })); } catch (e) { S.groups = []; }
    ids = S.groups.map(g => g.id);
  } else {
    try {
      const m = await getDoc(doc(db, "members", email));
      if (m.exists()) ids = Array.isArray(m.data().groups) ? m.data().groups : ["founding"];
    } catch (e) { ids = []; }
    if (!ids.length) return renderNotMember(user);
    const got = await Promise.all(ids.map(id => getDoc(doc(db, "groups", id)).then(d => d.exists() ? { id, ...d.data() } : null).catch(() => null)));
    S.groups = got.filter(Boolean);
    if (!S.groups.length) return screen(
      h("p", { class: "eyebrow" }, "Almost there"),
      h("h1", {}, "Getting things ", h("em", {}, "ready.")),
      h("p", { class: "cm-lead" }, "Your group's space is being set up. Check back in a few minutes."),
      h("p", { class: "cm-small" }, h("button", { class: "cm-link", onclick: () => signOut(auth) }, "Sign out")));
  }
  // Newest group first, so a man in two rounds lands in his current one
  S.groups.sort((a, b) => tsMs(b.createdAt || { toMillis: () => 0 }) - tsMs(a.createdAt || { toMillis: () => 0 }));
  let pick = null; try { pick = localStorage.getItem("cairnGroup"); } catch (e) {}
  S.gid = (S.groups.find(g => g.id === pick) || S.groups[0] || { id: "founding" }).id;
  S.group = S.groups.find(g => g.id === S.gid) || {};
  await loadEdition();
  await enterGroup();
}

// Load his profile for the group he's in. If he has one from another group, bring it over.
async function enterGroup() {
  try { localStorage.setItem("cairnGroup", S.gid); } catch (e) {}
  S.profile = null; S.profiles = {}; S.chats = []; S.surveyDone = false; S.doneLoaded = false;
  try { const snap = await getDoc(gdoc("profiles", S.user.uid)); S.profile = snap.exists() ? snap.data() : null; } catch (e) { S.profile = null; }
  if (!S.profile) {
    for (const g of S.groups) {
      if (g.id === S.gid) continue;
      try {
        const o = await getDoc(doc(db, "groups", g.id, "profiles", S.user.uid));
        if (o.exists()) {
          const { name, bio = "", photo = null } = o.data();
          const data = { name, bio, photo, joinedAt: serverTimestamp(), updatedAt: serverTimestamp() };
          await setDoc(gdoc("profiles", S.user.uid), data);
          S.profile = data; break;
        }
      } catch (e) {}
    }
  }
  await settle();
  if (!S.profile) { gate(true); put(root, h("div", { class: "cm-gate-mark", "aria-hidden": "true" }, h("img", { src: HOME + "img/cairn-men-logo-cream.svg", alt: "" })), renderProfileForm(true)); return; }
  startApp();
  try { sessionStorage.setItem("cairnOpened", "1"); } catch (e) {}
  if (location.hash.startsWith("#invite=") || location.hash === "#welcome") history.replaceState(null, "", location.pathname + "#s=general");
  render();
}

async function switchGroup(id) {
  if (id === S.gid) return;
  stopAll();
  S.gid = id; S.group = S.groups.find(g => g.id === id) || {}; S.openThrough = 1; S.surveyOpen = false; S.nudgeAt = 0;
  await loadEdition();
  gate(true); put(root, loader());
  history.replaceState(null, "", location.pathname + (location.hash === "#host" ? "#host" : "#s=general"));
  await enterGroup();
}

// One time only: everything from before groups existed becomes the Founding group, as is.
// Copies keep the same ids, so if it's interrupted it just finishes next time.
async function moveIntoFounding() {
  const fRef = doc(db, "groups", "founding");
  const f = await getDoc(fRef);
  if (f.exists() && f.data().movedAt) return;
  const old = await getDoc(doc(db, "settings", "group")).catch(() => null);
  const o = old && old.exists() ? old.data() : {};
  const head = { name: "Founding group", createdAt: (f.exists() && f.data().createdAt) || serverTimestamp(), openThrough: Number.isInteger(o.openThrough) ? o.openThrough : 1, surveyOpen: o.surveyOpen === true };
  if (o.nudgeAt) head.nudgeAt = o.nudgeAt;
  await setDoc(fRef, head, { merge: true });
  let b = writeBatch(db), n = 0;
  const put1 = async (ref, data) => { b.set(ref, data); if (++n >= 400) { await b.commit(); b = writeBatch(db); n = 0; } };
  const copy = async (from, to) => { for (const d of (await getDocs(collection(db, ...from))).docs) await put1(doc(db, ...to, d.id), d.data()); };
  await copy(["profiles"], ["groups", "founding", "profiles"]);
  for (const d of (await getDocs(collection(db, "posts"))).docs) {
    await put1(doc(db, "groups", "founding", "posts", d.id), d.data());
    await copy(["posts", d.id, "comments"], ["groups", "founding", "posts", d.id, "comments"]);
  }
  // Direct messages stay private to the men in them, so they aren't read or copied here.
  await copy(["surveyDone"], ["groups", "founding", "surveyDone"]);
  await copy(["feedback"], ["groups", "founding", "feedback"]);
  for (const d of (await getDocs(collection(db, "members"))).docs)
    if (!Array.isArray(d.data().groups)) await put1(d.ref, { ...d.data(), groups: ["founding"] });
  if (n) await b.commit();
  await setDoc(fRef, { movedAt: serverTimestamp() }, { merge: true });
}

function startApp() {
  // Lets the weekly pages show a "Back to the group" bar
  try { localStorage.setItem("cairnMember", "1"); S.admin ? localStorage.setItem("cairnHost", "1") : localStorage.removeItem("cairnHost"); } catch (e) {}
  // In the footer, swap "Member sign in" for "Sign out" while he's signed in
  document.querySelectorAll('.c-foot a[href$="community/"]').forEach(a => {
    a.textContent = "Sign out"; a.href = "#";
    a.addEventListener("click", ev => { ev.preventDefault(); signOut(auth).then(() => location.reload()); });
  });
  S.unsubs.push(onSnapshot(gdoc(), d => {
    const data = d.exists() ? d.data() : {};
    const wasDone = !!S.group.finishedAt;
    S.group = { id: S.gid, ...data };
    const gi = S.groups.findIndex(g => g.id === S.gid); if (gi >= 0) S.groups[gi] = S.group;
    const n = Number.isInteger(data.openThrough) ? data.openThrough : 1;
    const sv = data.surveyOpen === true && !data.finishedAt;
    const changedNow = n !== S.openThrough || sv !== S.surveyOpen || wasDone !== !!data.finishedAt;
    S.openThrough = n; S.surveyOpen = sv; S.nudgeAt = data.nudgeAt && data.nudgeAt.toMillis ? data.nudgeAt.toMillis() : 0;
    maybeNudge();
    loadEdition().then(edChanged => { if (edChanged && S.profile) render(); });
    if (changedNow && S.profile && (location.hash.startsWith("#s=") || location.hash === "#host" || !location.hash)) render();
  }, () => {}));
  // Whether he's already laid his stone. Only he can read this, and it isn't linked to his answers.
  S.unsubs.push(onSnapshot(gdoc("surveyDone", S.user.uid), d => {
    S.surveyDone = d.exists(); S.doneLoaded = true;
    paintSurveyBanner();
    maybeNudge();
  }, () => { S.doneLoaded = true; }));
  S.unsubs.push(onSnapshot(gcol("profiles"), snap => {
    snap.docChanges().forEach(ch => { if (ch.type === "removed") delete S.profiles[ch.doc.id]; else S.profiles[ch.doc.id] = ch.doc.data(); });
    document.querySelectorAll("[data-needs-profiles]").forEach(el => el.dispatchEvent(new Event("profiles")));
  }));
  // Things he's saved for later. Only he can see these.
  S.saved = {};
  S.unsubs.push(onSnapshot(gdoc("saved", S.user.uid), d => {
    S.saved = (d.exists() && d.data().items) || {};
    document.querySelectorAll("[data-needs-saved]").forEach(el => el.dispatchEvent(new Event("saved")));
  }, () => {}));
  // His own trail: weeks walked, and when he was last here (for Jason's dashboard only)
  S.walked = {};
  S.unsubs.push(onSnapshot(gdoc("trail", S.user.uid), d => {
    S.walked = (d.exists() && d.data().walked) || {};
    document.querySelectorAll("[data-needs-trail]").forEach(el => el.dispatchEvent(new Event("trail")));
  }, () => {}));
  stampSeen();
  // Reports come only to Jason
  S.reports = [];
  if (S.admin) S.unsubs.push(onSnapshot(gcol("reports"), snap => {
    S.reports = snap.docs.map(d => ({ id: d.id, ...d.data() })).sort((a, b) => tsMs(b.createdAt) - tsMs(a.createdAt));
    paintHostBadge();
    document.querySelectorAll("[data-needs-reports]").forEach(el => el.dispatchEvent(new Event("reports")));
  }, () => {}));
  // His bell: mentions, new posts, new shares, comments. Only he can read these.
  S.notes = []; let firstNotes = true;
  S.unsubs.push(onSnapshot(query(gcol("notes", S.user.uid, "items"), orderBy("at", "desc"), limit(80)), snap => {
    const fresh = firstNotes ? [] : snap.docChanges().filter(ch => ch.type === "added" && !ch.doc.data().read && !(ch.doc.metadata && ch.doc.metadata.hasPendingWrites)).map(ch => ({ id: ch.doc.id, ...ch.doc.data() }));
    firstNotes = false;
    S.notes = snap.docs.map(d => ({ id: d.id, ...d.data() }));
    paintBell();
    if (fresh.length === 1) toast(noteLine(fresh[0]));
    else if (fresh.length > 1) toast(`${fresh.length} new in the group`);
  }, () => {}));
  S.unsubs.push(onSnapshot(query(gcol("chats"), where("members", "array-contains", S.user.uid)), snap => {
    S.chats = snap.docs.map(d => ({ id: d.id, ...d.data() })).sort((a, b) => tsMs(b.lastAt) - tsMs(a.lastAt));
    paintBadge(); paintBell();
    document.querySelectorAll("[data-needs-chats]").forEach(el => el.dispatchEvent(new Event("chats")));
  }));
}

const unread = c => c.lastAt && c.lastUid && c.lastUid !== S.user.uid && tsMs(c.lastAt) > tsMs((c.seen || {})[S.user.uid] || { toMillis: () => 0 });
const noteLine = n => {
  const who = nameOf(n.from);
  if (n.kind === "mention") return `${who} mentioned you in ${n.where || "the group"}`;
  if (n.kind === "post") return `${who} posted in ${n.where || "the group"}`;
  if (n.kind === "toolbox") return `${who} added to the toolbox`;
  return `${who} commented in ${n.where || "the group"}`;
};
const unreadNotes = () => (S.notes || []).filter(n => !n.read);
function paintBell() {
  const n = unreadNotes().length + S.chats.filter(unread).length;
  const b = document.getElementById("cm-bell-n");
  if (b) { b.textContent = n > 99 ? "99+" : n; b.hidden = !n; }
  const bell = document.getElementById("cm-bell"); if (bell) bell.classList.toggle("has", !!n);
  try { if (navigator.setAppBadge) n ? navigator.setAppBadge(n) : navigator.clearAppBadge(); } catch (e) {}
  document.title = (n ? `(${n}) ` : "") + document.title.replace(/^\(\d+\+?\) /, "");
  // A quiet copper dot on any space with something new in it
  document.querySelectorAll(".cm-space[data-sid]").forEach(a => a.classList.toggle("new", unreadNotes().some(x => (x.href || "").split("&")[0] === "#s=" + a.dataset.sid)));
  if (document.getElementById("cm-bellpanel")) paintBellPanel();
}
function openBell() {
  if (document.getElementById("cm-bellpanel")) return closeBell();
  const panel = h("div", { id: "cm-bellpanel", class: "cm-bellpanel", role: "dialog", "aria-label": "What's new" });
  const shade = h("div", { class: "cm-bellshade", onclick: closeBell });
  document.body.append(shade, panel);
  paintBellPanel();
  requestAnimationFrame(() => { panel.classList.add("on"); shade.classList.add("on"); });
  document.addEventListener("keydown", bellKey);
}
function bellKey(e) { if (e.key === "Escape") closeBell(); }
function closeBell() {
  document.removeEventListener("keydown", bellKey);
  document.querySelectorAll("#cm-bellpanel, .cm-bellshade").forEach(x => x.remove());
}
function paintBellPanel() {
  const panel = document.getElementById("cm-bellpanel"); if (!panel) return;
  const chats = S.chats.filter(unread).map(c => {
    const others = (c.members || []).filter(u => u !== S.user.uid);
    const group = others.length > 1;
    return { chat: true, id: c.id, from: c.lastUid, at: c.lastAt, href: "#c=" + encodeURIComponent(c.id),
      line: group ? `${nameOf(c.lastUid)} in ${c.name || others.map(nameOf).join(", ")}` : `${nameOf(c.lastUid)} sent you a message`, text: c.lastText || "", read: false };
  });
  const notes = (S.notes || []).map(n => ({ ...n, line: noteLine(n) }));
  const all = [...chats, ...notes].sort((a, b) => (a.read - b.read) || (tsMs(b.at) - tsMs(a.at))).slice(0, 60);
  const go = async it => {
    closeBell();
    if (!it.chat && !it.read) updateDoc(gdoc("notes", S.user.uid, "items", it.id), { read: true }).catch(() => {});
    if (location.hash === it.href) render(); else location.hash = it.href;
  };
  const markAll = async () => {
    const un = unreadNotes(); if (!un.length) return;
    const b = writeBatch(db); un.forEach(n => b.update(gdoc("notes", S.user.uid, "items", n.id), { read: true }));
    try { await b.commit(); } catch (x) { toast(niceError(x)); }
  };
  const kindIcon = it => it.chat ? "✉" : it.kind === "mention" ? "@" : it.kind === "toolbox" ? "+" : it.kind === "post" ? "◆" : "❝";
  put(panel,
    h("div", { class: "cm-bellhead" }, h("div", {}, h("p", { class: "eyebrow" }, "In the group"), h("h2", {}, "What's ", h("em", {}, "new"))),
      unreadNotes().length ? h("button", { type: "button", class: "cm-link", onclick: markAll }, "Mark all read") : null,
      h("button", { type: "button", class: "cm-x cm-bellx", "aria-label": "Close", onclick: closeBell }, "×")),
    all.length ? h("div", { class: "cm-belllist" }, all.map(it => h("button", { type: "button", class: "cm-note-row" + (it.read ? "" : " unread") + " k-" + (it.chat ? "chat" : it.kind), onclick: () => go(it) },
      h("span", { class: "cm-note-av" }, avatar(it.from, 36), h("i", { "aria-hidden": "true" }, kindIcon(it))),
      h("span", { class: "cm-note-txt" }, h("b", {}, it.line), it.text ? h("span", { class: "cm-note-snip" }, it.text) : null, h("small", {}, when(it.at))))))
      : h("p", { class: "cm-empty" }, "All quiet. When someone posts, shares, comments or mentions you, it shows up here."));
}
function paintBadge() {
  const n = S.chats.filter(unread).length;
  const b = document.getElementById("cm-badge");
  if (b) { b.textContent = n; b.hidden = !n; }
}

// ---------------------------------------------------------------- TRAIL (weeks walked)
// Once every few hours is plenty for "last here"
function stampSeen() {
  const k = "cairnSeen_" + S.gid;
  try { if (Date.now() - Number(localStorage.getItem(k) || 0) < 6 * 3600e3) return; localStorage.setItem(k, String(Date.now())); } catch (e) {}
  setDoc(gdoc("trail", S.user.uid), { seenAt: serverTimestamp() }, { merge: true }).catch(() => {});
}
const weekSpaces = () => SPACES.filter(s => s.week);
const walkedCount = w => weekSpaces().filter(s => w[String(s.week)]).length;
function trailStones(w, size) {
  return h("div", { class: "cm-trail" + (size ? " " + size : "") },
    weekSpaces().map(s => h("span", { class: "cm-tstone" + (w[String(s.week)] ? " on" : "") + (s.week > weekNow() ? " ahead" : ""), title: `Week ${String(s.week).padStart(2, "0")} · ${s.short || s.name}` })));
}
function trailCard() {
  const box = h("section", { class: "cm-trailcard", "data-needs-trail": true });
  const paint = () => {
    const n = walkedCount(S.walked), total = weekSpaces().length;
    put(box, h("h2", { class: "cm-saved-h" }, "Your trail"),
      trailStones(S.walked),
      h("p", { class: "cm-small" }, n ? `${n} of ${total} weeks walked. You mark a week walked at the bottom of its page, whenever it feels done to you.` : "When a week feels done to you, mark it walked at the bottom of its page. Your stones show up here. It's just for you, and no one's keeping score."));
  };
  box.addEventListener("trail", paint); paint();
  return box;
}

// Jason only: a quiet look at how the group's doing. Never reads anyone's messages.
function pulseCard() {
  const box = h("div", { class: "cm-card flat cm-pulse", "data-needs-profiles": true }, h("h2", {}, "How the group's doing"), h("p", { class: "cm-empty" }, "Gathering…"));
  const weekAgo = Date.now() - 7 * 864e5;
  let data = null;
  const paint = () => {
    if (!data) return;
    const { trail, voice, postsWeek } = data;
    const men = Object.keys(S.profiles).filter(u => u !== S.user.uid);
    const seen = u => trail[u] && trail[u].seenAt && trail[u].seenAt.toMillis ? trail[u].seenAt.toMillis() : 0;
    const hereWeek = men.filter(u => seen(u) > weekAgo).length;
    const openWeeks = Math.min(weekNow(), weekSpaces().length);
    const ago = ms => { if (!ms) return "Not since the update"; const d = Math.floor((Date.now() - ms) / 864e5); return d < 1 ? "Here today" : d === 1 ? "Here yesterday" : `Last here ${d} days ago`; };
    const stat = (n, label) => h("div", { class: "cm-stat" }, h("b", {}, String(n)), h("small", {}, label));
    const rows = men.sort((a, b) => nameOf(a).localeCompare(nameOf(b))).map(u => {
      const quiet = !seen(u) || seen(u) < Date.now() - 14 * 864e5;
      const w = (trail[u] && trail[u].walked) || {};
      const v = voice[u] || 0;
      return h("div", { class: "cm-pulse-row" + (quiet ? " quiet" : "") },
        avatar(u, 36),
        h("div", { class: "cm-pulse-txt" },
          h("b", {}, nameOf(u)),
          h("small", {}, ago(seen(u))),
          h("small", {}, `${v} ${v === 1 ? "post or comment" : "posts and comments"} · ${walkedCount(w)} of ${openWeeks} open weeks walked`),
          trailStones(w, "sm")),
        quiet ? h("button", { class: "cm-btn sm", onclick: () => openDM(u) }, "Say hi") : null);
    });
    put(box, h("h2", {}, "How the group's doing"),
      h("div", { class: "cm-stats" }, stat(men.length, men.length === 1 ? "man" : "men"), stat(hereWeek, "here this week"), stat(postsWeek, postsWeek === 1 ? "post this week" : "posts this week"), stat(`${openWeeks}/${weekSpaces().length}`, "weeks open")),
      rows.length ? rows : h("p", { class: "cm-empty" }, "Once the men sign in, you'll see them here."),
      h("p", { class: "cm-small" }, "Anyone quiet for two weeks gets a Say hi button. Messages are never read or counted here. \"Last here\" starts counting from this update."));
  };
  box.addEventListener("profiles", paint);
  (async () => {
    try {
      const trail = {}; (await getDocs(gcol("trail"))).forEach(d => { trail[d.id] = d.data(); });
      const voice = {}; let postsWeek = 0;
      for (const d of (await getDocs(gcol("posts"))).docs) {
        const p = d.data(); voice[p.uid] = (voice[p.uid] || 0) + 1;
        if (p.createdAt && p.createdAt.toMillis && p.createdAt.toMillis() > weekAgo) postsWeek++;
        (await getDocs(gcol("posts", d.id, "comments"))).forEach(c => { const u = c.data().uid; voice[u] = (voice[u] || 0) + 1; });
      }
      data = { trail, voice, postsWeek }; paint();
    } catch (x) { put(box, h("h2", {}, "How the group's doing"), h("p", { class: "cm-err" }, niceError(x))); }
  })();
  return box;
}

// ---------------------------------------------------------------- ROUTER
const go = hash => { if (location.hash === hash) render(); else location.hash = hash; };
window.addEventListener("hashchange", () => { if (S.profile) render(); });

function parseHash() {
  const raw = location.hash.slice(1);
  if (raw.startsWith("s=")) { const [id, ...rest] = raw.slice(2).split("&"); const kv = Object.fromEntries(rest.map(x => x.split("="))); return { tab: "spaces", id: decodeURIComponent(id), p: kv.p || "", c: kv.c || "" }; }
  if (raw === "live") return { tab: "live" };
  if (raw.startsWith("c=")) return { tab: "messages", chat: decodeURIComponent(raw.slice(2)) };
  if (["messages", "members", "you", "host", "new"].includes(raw)) return { tab: raw };
  return { tab: "spaces", id: "general" };
}

function shell(active, body) {
  gate(false);
  const tab = (id, label, href, extra) => h("a", { href, class: "cm-tab" + (active === id ? " on" : ""), "aria-current": active === id ? "page" : null }, label, extra || null);
  const badge = h("span", { id: "cm-badge", class: "cm-badge", hidden: true });
  put(root, 
    h("nav", { class: "cm-tabs", "aria-label": "Community" },
      tab("spaces", "Spaces", "#s=general"),
      tab("messages", "Messages", "#messages", badge),
      tab("members", "Members", "#members"),
      tab("you", "You", "#you"),
      S.admin ? tab("host", "Host", "#host", h("span", { id: "cm-hbadge", class: "cm-badge", hidden: true })) : null,
      h("button", { type: "button", id: "cm-bell", class: "cm-bell", "aria-label": "What's new", onclick: openBell },
        svgIcon('<path d="M6 16.5V11a6 6 0 1 1 12 0v5.5l1.5 2h-15zM10 20.5a2 2 0 0 0 4 0" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round"/>'),
        h("span", { id: "cm-bell-n", class: "cm-badge", hidden: true }))),
    groupBar(),
    h("div", { id: "cm-svbanner" }),
    body);
  paintBadge();
  paintHostBadge();
  paintSurveyBanner();
  paintBell();
}
function paintHostBadge() {
  const b = document.getElementById("cm-hbadge"); if (!b) return;
  const n = S.reports.filter(r => !r.handled).length;
  b.textContent = n; b.hidden = !n;
}

// Shown only when it matters: a switcher if he's in more than one group,
// and a quiet line once his group has finished the ten weeks.
const groupName = g => (g && g.name) || "Your group";
function groupBar() {
  const many = S.groups.length > 1;
  const done = !!S.group.finishedAt;
  if (!many && !done) return null;
  const bar = h("div", { class: "cm-groupbar" });
  if (many) {
    const sel = h("select", { class: "cm-groupsel", "aria-label": "Switch group", onchange: e => switchGroup(e.target.value) },
      S.groups.map(g => h("option", { value: g.id, selected: g.id === S.gid }, groupName(g) + (g.finishedAt && g.id !== S.gid ? " · finished" : ""))));
    bar.append(h("label", { class: "cm-groupsel-wrap" }, h("small", {}, "Group"), sel));
  }
  if (done) bar.append(h("span", { class: "cm-finished" }, "✓ Finished the trail", many ? null : ` · ${groupName(S.group)}`));
  return bar;
}

// Straight to the post or comment a note is about: open its comments, scroll to it, light it up
function jumpTo(f) {
  const t0 = Date.now();
  const tick = () => {
    if (S.focus !== f) return;
    const post = document.querySelector(`[data-pid="${CSS.escape(f.p)}"]`);
    if (!post) { if (Date.now() - t0 < 6000) return setTimeout(tick, 150); return; }
    let target = post;
    if (f.c) {
      const tg = post.querySelector(".cm-ctoggle");
      const wrap = post.querySelector(".cm-comments");
      if (wrap && wrap.hidden && tg) tg.click();
      const c = post.querySelector(`[data-cid="${CSS.escape(f.c)}"]`);
      if (!c) { if (Date.now() - t0 < 6000) return setTimeout(tick, 150); }
      else target = c;
    }
    target.scrollIntoView({ block: "center", behavior: "smooth" });
    target.classList.remove("cm-flash"); void target.offsetWidth; target.classList.add("cm-flash");
    S.focus = null;
    history.replaceState(null, "", location.pathname + location.search + location.hash.split("&")[0]);
  };
  setTimeout(tick, 60);
}
function render() {
  if (!S.user || !S.profile) return;
  stopView();
  const v = parseHash();
  window.scrollTo(0, 0);
  document.body.classList.toggle("cm-in-chat", v.tab === "messages" && !!v.chat);
  if (v.tab === "spaces") { S.focus = v.p ? { p: v.p, c: v.c } : null; renderSpaces(v.id); if (S.focus) jumpTo(S.focus); return; }
  if (v.tab === "messages") return v.chat ? renderChat(v.chat) : renderInbox();
  if (v.tab === "new") return renderNewChat();
  if (v.tab === "live") return renderLive();
  if (v.tab === "members") return renderMembers();
  if (v.tab === "you") return shell("you", h("div", {}, trailCard(), renderProfileForm(false), savedList()));
  if (v.tab === "host" && S.admin) return renderHost();
  go("#s=general");
}

// Like a text on iPhone: a small "Edited" line under anything that's been changed
const editedLine = (ts, cls) => ts ? h("p", { class: "cm-edited" + (cls ? " " + cls : "") }, "Edited") : null;

// ---------------------------------------------------------------- REACTIONS (shared)
// Tap a reaction to add yours or take it back. Any emoji works.
function reactor(ref, getCur) {
  return async emoji => {
    const cur = getCur(), reactions = cur.reactions || {}, mine = reactions[S.user.uid];
    const counts = {}; Object.values(reactions).forEach(e => { counts[e] = (counts[e] || 0) + 1; });
    const order = (Array.isArray(cur.rorder) ? cur.rorder : []).filter(e => counts[e]);
    Object.keys(counts).forEach(e => { if (!order.includes(e)) order.unshift(e); });
    const others = Object.entries(reactions).filter(([u]) => u !== S.user.uid).map(([, e]) => e);
    const next = order.filter(e => e !== mine || others.includes(e));
    const off = mine === emoji;
    if (!off && !next.includes(emoji)) next.push(emoji);
    try { await updateDoc(ref, { [`reactions.${S.user.uid}`]: off ? deleteField() : emoji, rorder: next.slice(-20) }); }
    catch (x) { toast(niceError(x)); }
  };
}
function reactionBar(cur, react, openSheet) {
  const reactions = cur.reactions || {}, mine = reactions[S.user.uid];
  const counts = {}; Object.values(reactions).forEach(e => { counts[e] = (counts[e] || 0) + 1; });
  const order = (Array.isArray(cur.rorder) ? cur.rorder : []).filter(e => counts[e]);
  Object.keys(counts).forEach(e => { if (!order.includes(e)) order.unshift(e); });
  const add = h("button", { type: "button", class: "cm-chip cm-add", "aria-label": "React or more options", title: "React", onclick: openSheet });
  add.append(svgIcon(ICON_SMILE), h("span", {}, "+"));
  return h("div", { class: "cm-react" },
    add,
    h("span", { class: "cm-reacted" }, order.slice().reverse().map(e => h("button", { type: "button", class: "cm-chip" + (mine === e ? " mine" : ""), onclick: () => react(e), "aria-label": `${e} ${counts[e]}` }, e, " ", h("b", {}, counts[e])))));
}
// Press and hold anything to open its options, like a text message
function longPress(el, fn) {
  let t = null, x0 = 0, y0 = 0;
  const stop = () => { clearTimeout(t); t = null; };
  el.addEventListener("pointerdown", e => { if (e.target.closest("a,button,textarea,input")) return; x0 = e.clientX; y0 = e.clientY; t = setTimeout(() => { t = null; el.dataset.held = "1"; fn(); }, 480); });
  el.addEventListener("pointermove", e => { if (t && Math.hypot(e.clientX - x0, e.clientY - y0) > 10) stop(); });
  ["pointerup", "pointercancel", "pointerleave"].forEach(ev => el.addEventListener(ev, stop));
  el.addEventListener("contextmenu", e => { if (!e.target.closest("a,img")) e.preventDefault(); });
}

// ---------------------------------------------------------------- THE OPTIONS SHEET
// One sheet for posts, comments and messages: quick reactions, the full emoji list,
// then Reply, Copy, Save, Edit and Delete (his own), Pin (Jason), Report (someone else's).
let pickerLib = null;
const loadPicker = () => pickerLib || (pickerLib = import("https://cdn.jsdelivr.net/npm/emoji-picker-element@1/index.js"));
function closeSheet() {
  const b = document.querySelector(".cm-sheet-back"); if (!b) return;
  b.classList.add("out"); document.body.classList.remove("cm-sheet-open");
  setTimeout(() => b.remove(), 220);
}
document.addEventListener("keydown", e => { if (e.key === "Escape") closeSheet(); });
function openSheet(o) {
  document.querySelectorAll(".cm-sheet-back").forEach(b => b.remove());
  const sheet = h("div", { class: "cm-sheet", role: "dialog", "aria-modal": "true", "aria-label": "Options" });
  const back = h("div", { class: "cm-sheet-back", onclick: e => { if (e.target === back) closeSheet(); } }, sheet);
  const mine = o.owner === S.user.uid;
  const item = (label, fn, cls) => h("button", { type: "button", class: "cm-si" + (cls ? " " + cls : ""), onclick: fn }, label);
  const saved = o.save && S.saved[o.save.key];

  const main = () => put(sheet,
    h("div", { class: "cm-sheet-grab", "aria-hidden": "true" }),
    o.react ? h("div", { class: "cm-sheet-quick" },
      EMOJI.map(e => h("button", { type: "button", "aria-label": "React " + e, onclick: () => { closeSheet(); o.react(e); } }, e)),
      h("button", { type: "button", class: "cm-sheet-more", "aria-label": "All emojis", onclick: all }, "+")) : null,
    h("div", { class: "cm-sheet-list" },
      o.reply ? item("Reply", () => { closeSheet(); o.reply(); }) : null,
      o.text ? item("Copy text", () => {
        closeSheet();
        (navigator.clipboard ? navigator.clipboard.writeText(o.text) : Promise.reject()).then(() => toast("Copied"), () => prompt("Copy this", o.text));
      }) : null,
      o.save ? item(saved ? "Remove from saved" : "Save for later", async () => {
        closeSheet();
        const ref = gdoc("saved", S.user.uid);
        try {
          if (saved) { await updateDoc(ref, { [`items.${o.save.key}`]: deleteField() }); toast("Removed from saved"); }
          else { await setDoc(ref, { items: { [o.save.key]: { ...o.save.item, at: Date.now() } } }, { merge: true }); toast("Saved. Find it under You."); }
        } catch (x) { toast(niceError(x)); }
      }) : null,
      mine && o.edit ? item("Edit", () => { closeSheet(); o.edit(); }) : null,
      o.pin && S.admin ? item(o.pin.on ? "Unpin" : "Pin to the top", () => { closeSheet(); o.pin.toggle(); }) : null,
      !mine && !S.admin && o.report ? item("Report to Jason", report, "cm-si-quiet") : null,
      (mine || (S.admin && o.hostCanDelete)) && o.del ? item("Delete", () => { closeSheet(); o.del(); }, "cm-si-danger") : null),
    h("button", { type: "button", class: "cm-sheet-cancel", onclick: closeSheet }, "Cancel"));

  function all() {
    const holder = h("div", { class: "cm-sheet-picker" }, h("p", { class: "cm-empty" }, "Loading emojis…"));
    put(sheet, h("div", { class: "cm-sheet-grab", "aria-hidden": "true" }),
      h("div", { class: "cm-sheet-top" }, h("button", { type: "button", class: "cm-link", onclick: main }, "← Back"), h("b", {}, "All emojis")),
      holder);
    loadPicker().then(() => {
      const p = document.createElement("emoji-picker");
      p.className = "dark";
      p.addEventListener("emoji-click", ev => { closeSheet(); o.react(ev.detail.unicode); });
      put(holder, p);
    }, () => put(holder, h("p", { class: "cm-err" }, "Couldn't load the full list. Check your connection and try again.")));
  }

  function report() {
    const note = h("textarea", { rows: 3, maxlength: 1000, placeholder: "What's going on? Optional." });
    const msg = h("p", { class: "cm-err", role: "status" });
    const send = h("button", { type: "button", class: "cm-btn sm", onclick: async () => {
      send.disabled = true;
      try {
        await addDoc(gcol("reports"), {
          by: S.user.uid, about: o.owner || "", kind: o.report.kind, where: o.report.where || "",
          text: (o.text || "(a photo)").slice(0, 1200), note: note.value.trim(), createdAt: serverTimestamp()
        });
        put(sheet, h("div", { class: "cm-sheet-grab", "aria-hidden": "true" }),
          h("div", { class: "cm-sheet-done" }, h("b", {}, "Sent. Thanks for saying something."),
            h("p", {}, "Jason will see it and may reach out to you.")),
          h("button", { type: "button", class: "cm-sheet-cancel", onclick: closeSheet }, "Done"));
      } catch (x) { msg.textContent = niceError(x); send.disabled = false; }
    } }, "Send to Jason");
    put(sheet, h("div", { class: "cm-sheet-grab", "aria-hidden": "true" }),
      h("div", { class: "cm-sheet-report" },
        h("b", { class: "cm-sheet-h" }, "Report to Jason"),
        h("p", { class: "cm-sheet-sub" }, "Only Jason sees this. He won't share who sent it without asking you first. Nothing changes in the group."),
        h("blockquote", { class: "cm-sheet-quote" }, h("small", {}, nameOf(o.owner)), h("span", {}, (o.text || "(a photo)").slice(0, 280))),
        note, msg,
        h("div", { class: "cm-row" }, send, h("button", { type: "button", class: "cm-ghost", onclick: main }, "Back"))));
    note.focus();
  }

  main();
  document.body.append(back);
  document.body.classList.add("cm-sheet-open");
  requestAnimationFrame(() => back.classList.add("in"));
}

// ---------------------------------------------------------------- SAVED (under You)
function savedList() {
  const box = h("section", { class: "cm-saved", "data-needs-saved": true, "data-needs-profiles": true });
  const paint = () => {
    const items = Object.entries(S.saved || {}).sort((a, b) => (b[1].at || 0) - (a[1].at || 0));
    put(box, h("h2", { class: "cm-saved-h" }, "Saved"),
      items.length ? items.map(([key, it]) => h("div", { class: "cm-saved-row" },
        h("div", { class: "cm-saved-txt" }, h("small", {}, nameOf(it.uid), it.label ? " · " + it.label : ""), h("p", {}, it.text || "(a photo)")),
        h("div", { class: "cm-saved-btns" },
          it.href ? h("a", { class: "cm-link", href: it.href }, "Open") : null,
          h("button", { class: "cm-link", onclick: () => updateDoc(gdoc("saved", S.user.uid), { [`items.${key}`]: deleteField() }).catch(x => toast(niceError(x))) }, "Remove"))))
        : h("p", { class: "cm-empty" }, "Nothing saved yet. Press and hold a post, comment or message, then tap Save for later."));
  };
  box.addEventListener("saved", paint); box.addEventListener("profiles", paint); paint();
  return box;
}

// ---------------------------------------------------------------- SPACES
// ---------------------------------------------------------------- home screen app
let installPrompt = null;
addEventListener("beforeinstallprompt", e => { e.preventDefault(); installPrompt = e; });
if ("serviceWorker" in navigator) navigator.serviceWorker.register(HOME + "sw.js").catch(() => {});
const isApp = () => matchMedia("(display-mode: standalone)").matches || navigator.standalone === true;
// The first time he opens the app: what actually matters, in three lines. Then it's gone.
function welcomeTip() {
  let seen = false;
  try { seen = localStorage.getItem("cairnWelcomed") === "1"; } catch (e) {}
  if (seen) return null;
  const card = h("div", { class: "cm-welcome" });
  const done = () => { try { localStorage.setItem("cairnWelcomed", "1"); } catch (e) {} card.remove(); };
  const wk = weekSpaces().filter(x => x.week <= weekNow()).pop();
  const row = (n, t, d) => h("li", {}, h("span", { class: "cm-welcome-n" }, n), h("span", {}, h("b", {}, t), h("small", {}, d)));
  put(card,
    h("p", { class: "eyebrow" }, "Welcome in"),
    h("h2", {}, "All you really need is ", h("em", {}, "Wednesday.")),
    h("p", { class: "cm-small" }, "Everything else here is extra, for whenever you want it. Nothing to keep up with."),
    h("ol", {},
      row("1", "Show up", "That's the whole thing. We'll take it from there."),
      row("2", "This week's page", "The topic and a few questions. Skim it before we meet, or don't."),
      row("3", "Base Camp", "Say anything, anytime. Or just read along.")),
    h("div", { class: "cm-apptip-btns" },
      wk ? h("a", { class: "cm-btn sm", href: weekHref(wk.id), onclick: done }, "Open this week") : null,
      h("button", { class: "cm-ghost", onclick: done }, "Got it")));
  return card;
}
function installTip() {
  let seen = false;
  try { seen = localStorage.getItem("cairnTipDone") === "1"; } catch (e) {}
  if (isApp() || seen) return null;
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent);
  const card = h("div", { class: "cm-apptip" });
  const done = () => { try { localStorage.setItem("cairnTipDone", "1"); } catch (e) {} card.remove(); };
  const how = ios
    ? h("p", {}, "Tap the Share button (bottom of the screen in Safari, top right in Chrome), then Add to Home Screen. Cairn opens full screen, one tap away.")
    : h("p", {}, "Tap the ⋮ menu in your browser, then Add to Home screen or Install app. Cairn opens full screen, one tap away.");
  put(card,
    h("img", { src: HOME + "img/icon-192.png", alt: "", width: 52, height: 52 }),
    h("div", {}, h("b", {}, "Put Cairn on your home screen"), how,
      h("div", { class: "cm-apptip-btns" },
        (!ios && installPrompt) ? h("button", { class: "cm-btn sm", onclick: async () => { installPrompt.prompt(); await installPrompt.userChoice.catch(() => {}); installPrompt = null; done(); } }, "Add it now") : null,
        h("button", { class: "cm-ghost", onclick: done }, "Got it"))));
  return card;
}

// ---------------------------------------------------------------- emoji picker for any text box
const EMOJIS = "😀 😂 🤣 😊 🙂 😉 😍 🥲 😅 😎 🤔 😮 😢 😭 😤 🙏 👍 👊 🤝 👏 💪 🙌 ❤️ 🧡 🔥 ✨ 💯 🎉 🌄 🏔️ 🌲 🌊 ☀️ 🌙 ☕ 🍺 🏃 🧘 📚 ✅".split(" ");
function emojiBtn(ta) {
  const wrap = h("span", { class: "cm-emoji" });
  const pop = h("div", { class: "cm-emoji-pop", hidden: true });
  EMOJIS.forEach(e => pop.append(h("button", { type: "button", onclick: ev => {
    ev.preventDefault();
    if (ta.isRich) { ta.insertText(e); pop.hidden = true; return; }
    const s = ta.selectionStart ?? ta.value.length, en = ta.selectionEnd ?? ta.value.length;
    ta.value = ta.value.slice(0, s) + e + ta.value.slice(en);
    const p = s + e.length; ta.setSelectionRange(p, p); ta.dispatchEvent(new Event("input"));
    pop.hidden = true;
  } }, e)));
  const btn = h("button", { type: "button", class: "cm-ghost cm-icon-btn", "aria-label": "Add an emoji", title: "Add an emoji", onclick: ev => { ev.preventDefault(); pop.hidden = !pop.hidden; } });
  btn.append(svgIcon(ICON_SMILE));
  document.addEventListener("click", ev => { if (!wrap.contains(ev.target)) pop.hidden = true; });
  put(wrap, btn, pop);
  return wrap;
}

function spaceChips(activeId) {
  const chips = h("div", { class: "cm-spaces", role: "list" },
    SPACES.map(s => [h("a", {
      role: "listitem", href: "#s=" + encodeURIComponent(s.id), "data-sid": s.id,
      class: "cm-space" + (s.id === activeId ? " on" : "") + (s.week && s.week > weekNow() ? " locked" : "")
    }, s.week ? h("small", {}, `Week ${String(s.week).padStart(2, "0")}`) : h("small", { "aria-hidden": "true", style: "visibility:hidden" }, "Week 00"), s.short || s.name),
      s.id === "general" ? h("a", { role: "listitem", href: "#s=gathering", "data-sid": "gathering", class: "cm-space cm-space-live" + (activeId === "gathering" ? " on" : "") }, h("small", {}, "Live"), "Gathering") : null,
      s.id === "general" ? h("a", { role: "listitem", href: "#s=toolbox", "data-sid": "toolbox", class: "cm-space cm-space-tb" + (activeId === "toolbox" ? " on" : "") }, h("small", {}, "Shared"), "Toolbox") : null]).flat(),
    (S.surveyOpen || S.admin) ? h("a", { role: "listitem", href: "#s=survey", class: "cm-space cm-space-sv" + (activeId === "survey" ? " on" : "") + (S.surveyOpen ? "" : " locked") },
      h("small", {}, "The finish"), "Add your stone") : null);
  return chips;
}

// Host only: what he sees inside a week the group hasn't reached yet
function hostLockNote(space) {
  const wk = String(space.week).padStart(2, "0");
  if (space.week === weekNow() + 1) {
    const btn = h("button", { class: "cm-btn sm", type: "button", onclick: async () => {
      if (!confirm(`Open Week ${wk} for the group?`)) return;
      btn.disabled = true; await setOpen(space.week); btn.disabled = false;
    } }, `Open Week ${wk} for the group`);
    return h("div", { class: "cm-note" }, h("p", {}, "Only you can see inside this one for now. When you're ready, open it here."), btn);
  }
  const nxt = String(weekNow() + 1).padStart(2, "0");
  return h("div", { class: "cm-note" }, h("p", {}, `Only you can see inside this one for now. Weeks open in order, so Week ${nxt} comes first.`));
}

function renderSpaces(id) {
  if (id === "survey" && (S.surveyOpen || S.admin)) return renderSurvey();
  if (id === "toolbox") return renderToolbox();
  if (id === "gathering") return renderGathering();
  const space = SPACES.find(s => s.id === id) || SPACES[0];
  const open = spaceOpen(space);
  const chips = spaceChips(space.id);
  const feed = h("div", { class: "cm-feed" });
  const body = h("div", { class: "cm-main" },
    chips,
    space.week ? null : (welcomeTip() || installTip()),
    space.id === "general" ? liveCard(true) : null,
    h("header", { class: "cm-space-head" },
      h("p", { class: "eyebrow" }, space.week ? `Week ${String(space.week).padStart(2, "0")}` : "Open to everyone"),
      h("h1", {}, space.name),
      space.blurb ? h("p", { class: "cm-lead" }, space.blurb) : null,
      space.week ? h("a", { class: "cm-small-link", href: weekHref(space.id) }, "Open this week's topic and readings ↗") : null,
      null),
    (S.admin && space.week && space.week > weekNow()) ? hostLockNote(space) : null,
    open ? composer(space.id) : h("div", { class: "cm-note" }, h("p", {}, "This space opens when the group reaches this week. Have a look at what's ahead in the meantime.")),
    feed);
  shell("spaces", body);
  setTimeout(() => { const on = chips.querySelector(".on"); if (on) on.scrollIntoView({ inline: "center", block: "nearest" }); }, 0);
  if (!open) return;

  const nodes = new Map();
  feed.append(h("p", { class: "cm-empty" }, "Loading…"));
  S.viewUnsubs.push(onSnapshot(query(gcol("posts"), where("space", "==", space.id)), snap => {
    const posts = snap.docs.map(d => ({ id: d.id, ...d.data() })).sort((a, b) => (!!b.pinned - !!a.pinned) || (tsMs(b.createdAt) - tsMs(a.createdAt)));
    if (!posts.length) { put(feed, h("p", { class: "cm-empty" }, "Nothing here yet. Start the conversation.")); nodes.clear(); return; }
    const seen = new Set();
    const empty = feed.querySelector(".cm-empty"); if (empty) empty.remove();
    posts.forEach((p, i) => {
      seen.add(p.id);
      let n = nodes.get(p.id);
      if (!n) { n = postNode(p); nodes.set(p.id, n); }
      else n.update(p);
      if (feed.children[i] !== n.el) feed.insertBefore(n.el, feed.children[i] || null);
    });
    for (const [pid, n] of nodes) if (!seen.has(pid)) { n.stop(); n.el.remove(); nodes.delete(pid); }
  }, err => { put(feed, h("p", { class: "cm-err" }, niceError(err))); }));
  S.viewUnsubs.push(() => nodes.forEach(n => n.stop()));
}

// ---------------------------------------------------------------- TOOLBOX (each group's own)
// The men fill in a few fields. The app does the rest: finds the cover, sorts it, styles it.
const BOOKSHOP_ID = "132116";
// Add the Amazon Associates tag here once approved (like "cairn-20") and an Amazon link shows next to Bookshop.
const AMAZON_TAG = "";
const isbn10 = i13 => { const c = i13.slice(3, 12); const t = [...c].reduce((a, d, i) => a + (10 - i) * +d, 0) % 11; const k = (11 - t) % 11; return c + (k === 10 ? "X" : k); };
const TB_KINDS = {
  book: { label: "The library", note: "Books the men have passed along." },
  wisdom: { label: "Wisdom", note: "Ideas worth keeping, in our own words." },
  link: { label: "Listen, watch, read", note: "Podcasts, videos and articles that helped." }
};
const httpsOnly = u => /^https:\/\/[^\s]+$/.test(u || "");
// Whatever he pastes or types (www.site.com, site.com/page, http://…, even "https//…") becomes one clean, secure https:// link
function cleanUrl(raw) {
  let u = (raw || "").trim().replace(/\s+/g, "");
  if (!u) return "";
  u = u.replace(/^https?(?=[:\/])/i, "").replace(/^[:\/]+/, "");
  try {
    const x = new URL("https://" + u);
    if (!/^[a-z0-9-]+(\.[a-z0-9-]+)*\.[a-z]{2,}$/i.test(x.hostname)) return "";
    return x.href.slice(0, 600);
  } catch (e) { return ""; }
}
const ytId = u => { const m = /(?:youtube\.com\/(?:watch\?(?:.*&)?v=|shorts\/|live\/)|youtu\.be\/)([\w-]{11})/.exec(u || ""); return m ? m[1] : ""; };
const linkKind = u => /youtube\.com|youtu\.be|vimeo\.com/.test(u) ? "Watch" : /spotify\.com|podcasts\.apple\.com|overcast\.fm|pca\.st|podbean|simplecast|libsyn|audible/.test(u) ? "Listen" : "Read";
const siteOf = u => { try { return new URL(u).hostname.replace(/^www\./, ""); } catch (e) { return ""; } };
// **bold**, *italic* and __underline__, plus links. Built as nodes, never as HTML.
// Formatting is stored as plain text with **bold**, *italic* and __underline__ marks (never HTML),
// and shown as real bold, italic and underline. These turn one into the other.
function richRuns(t) {
  const toks = []; let i = 0, buf = "";
  const flush = () => { if (buf) { toks.push({ s: buf }); buf = ""; } };
  while (i < t.length) {
    const c = t[i];
    if (c === "\\" && "*_\\[]".includes(t[i + 1] || "")) { buf += t[i + 1]; i += 2; continue; }
    if (c === "[") { const mn = /^\[@((?:\\.|[^\]\\\n]){1,60})\]\(@([A-Za-z0-9_-]{1,128})\)/.exec(t.slice(i)); if (mn) { flush(); toks.push({ s: "@" + mn[1].replace(/\\(.)/g, "$1"), mention: mn[2] }); i += mn[0].length; continue; } }
    if (c === "[") { const lk = /^\[((?:\\.|[^\]\\\n]){1,300})\]\((https:\/\/[^\s)]{1,600})\)/.exec(t.slice(i)); if (lk) { flush(); toks.push({ s: lk[1].replace(/\\(.)/g, "$1"), href: lk[2] }); i += lk[0].length; continue; } }
    const m = t.startsWith("**", i) ? "**" : t.startsWith("__", i) ? "__" : c === "*" ? "*" : "";
    if (m) { flush(); toks.push({ m }); i += m.length; continue; }
    buf += c; i++;
  }
  flush();
  // A mark only counts if it has a partner; a lone one stays as typed
  for (const m of ["**", "__", "*"]) { const at = toks.filter(x => x.m === m); if (at.length % 2) { const last = at[at.length - 1]; delete last.m; last.s = m; } }
  const runs = [], on = { "**": false, "__": false, "*": false };
  toks.forEach(x => { if (x.m) on[x.m] = !on[x.m]; else runs.push({ s: x.s, href: x.href, mention: x.mention, b: on["**"], u: on["__"], i: on["*"] }); });
  return runs;
}
function runNodes(runs, links) {
  return runs.map(r => {
    if (r.mention) {
      let m = links ? h("a", { class: "cm-mention", href: "#members", title: nameOf(r.mention) }, r.s)
        : h("span", { class: "cm-mention", contenteditable: "false", "data-uid": r.mention }, r.s);
      if (r.b) m = h("b", {}, m);
      return m;
    }
    const site = r.href ? siteOf(r.href) : "";
    const honest = !r.href || !links || r.s.toLowerCase().includes(site.toLowerCase());
    let n = r.href ? h("a", links ? { href: r.href, target: "_blank", rel: "noopener noreferrer nofollow" } : { href: r.href }, honest ? r.s : `${r.s} (${site})`) : links ? linkify(r.s) : document.createTextNode(r.s);
    if (r.i) n = h("i", {}, n);
    if (r.u) n = h("u", {}, n);
    if (r.b) n = h("b", {}, n);
    return n;
  });
}
function richText(t) { return runNodes(richRuns(t || ""), true); }
// What's typed in a formatting box, back to marked-up text
function richSerialize(root) {
  const runs = [];
  const push = (s, f) => { if (!s) return; const last = runs[runs.length - 1]; if (last && !last.href && !f.href && !last.mention && !f.mention && last.b === f.b && last.i === f.i && last.u === f.u) last.s += s; else runs.push({ s, ...f }); };
  const ends = () => { const last = runs[runs.length - 1]; return !last || last.s.endsWith("\n"); };
  const walk = (n, f) => {
    if (n.nodeType === 3) return push(n.nodeValue.replace(/ /g, " "), f);
    if (n.nodeType !== 1) return;
    const tag = n.tagName, st = n.style || {};
    if (tag === "BR") { if (!(n.parentNode !== root && n === n.parentNode.lastChild && n.parentNode.childNodes.length === 1)) push("\n", { b: false, i: false, u: false }); return; }
    const g = { b: f.b || tag === "B" || tag === "STRONG" || /^(bold|[6-9]00)$/.test(st.fontWeight || ""), i: f.i || tag === "I" || tag === "EM" || st.fontStyle === "italic", u: f.u || tag === "U" || /underline/.test(st.textDecoration || st.textDecorationLine || "") };
    if (n.dataset && n.dataset.uid) { const nm = n.textContent.replace(/^@/, "").trim(); if (nm) return push("@" + nm, { b: g.b, i: false, u: false, mention: n.dataset.uid }); return; }
    if (tag === "A") { const href = cleanUrl(n.getAttribute("href") || ""); const txt = n.textContent.replace(/\u00a0/g, " "); if (href && txt.trim()) return push(txt, { b: g.b, i: g.i, u: g.u, href }); }
    const block = tag === "DIV" || tag === "P";
    if (block && !ends()) push("\n", { b: false, i: false, u: false });
    if (block && n.childNodes.length === 1 && n.firstChild.tagName === "BR") { push("\n", { b: false, i: false, u: false }); return; }
    n.childNodes.forEach(c => walk(c, g));
  };
  root.childNodes.forEach(c => walk(c, { b: false, i: false, u: false }));
  const esc = s => s.replace(/[\\*_\[\]]/g, "\\$&");
  return runs.map(r => {
    if (r.mention) return (r.b ? "**" : "") + "[@" + esc(r.s.replace(/^@/, "")) + "](@" + r.mention + ")" + (r.b ? "**" : "");
    if (r.href) { const o = (r.b ? "**" : "") + (r.u ? "__" : "") + (r.i ? "*" : ""), c = (r.i ? "*" : "") + (r.u ? "__" : "") + (r.b ? "**" : ""); return o + "[" + esc(r.s.trim()) + "](" + r.href + ")" + c; }
    if (!(r.b || r.i || r.u) || !r.s.trim()) return esc(r.s);
    const lead = r.s.match(/^\s*/)[0], trail = r.s.match(/\s*$/)[0], core = esc(r.s.trim());
    const o = (r.b ? "**" : "") + (r.u ? "__" : "") + (r.i ? "*" : ""), c = (r.i ? "*" : "") + (r.u ? "__" : "") + (r.b ? "**" : "");
    return lead + o + core + c + trail;
  }).join("").replace(/\n+$/, "");
}
// A box where B, I and U actually turn the words bold, italic or underlined
function richEditor({ placeholder = "", minRows = 3, max = 1500 } = {}) {
  const el = h("div", { class: "cm-rich", contenteditable: "true", role: "textbox", "aria-multiline": "true", "data-placeholder": placeholder, style: `min-height:${minRows * 1.6 + 1.4}em` });
  el.isRich = true; el.max = max;
  const empty = () => el.classList.toggle("is-empty", !el.textContent.trim() && !el.querySelector("br + br"));
  Object.defineProperty(el, "value", {
    get: () => richSerialize(el).slice(0, max),
    set: v => { clear(el); (v || "").split("\n").forEach((line, k) => { if (k) el.append(h("br")); el.append(...runNodes(richRuns(line), false)); }); empty(); }
  });
  let saved = null;
  const keep = () => { const sel = getSelection(); if (sel.rangeCount && el.contains(sel.anchorNode)) saved = sel.getRangeAt(0).cloneRange(); };
  el.addEventListener("keyup", keep); el.addEventListener("mouseup", keep); el.addEventListener("input", () => { keep(); empty(); });
  el.restore = () => { el.focus(); if (saved) { const sel = getSelection(); sel.removeAllRanges(); sel.addRange(saved); } };
  el.insertText = t => { el.restore(); document.execCommand("insertText", false, t); keep(); empty(); };
  // Pasted text comes in plain; he can format it here
  el.addEventListener("paste", e => { e.preventDefault(); const t = (e.clipboardData || window.clipboardData).getData("text/plain"); document.execCommand("insertText", false, t); });
  el.addEventListener("keydown", e => {
    if (e.key === "Enter") { e.preventDefault(); document.execCommand("insertLineBreak") || document.execCommand("insertHTML", false, "<br><br>"); }
    if ((e.metaKey || e.ctrlKey) && /^[biu]$/i.test(e.key)) { e.preventDefault(); document.execCommand({ b: "bold", i: "italic", u: "underline" }[e.key.toLowerCase()]); el.dispatchEvent(new Event("input")); }
  });
  mentionAssist(el, keep, empty);
  empty();
  return el;
}
// Type @ and the men in the group come up: small photo and name. Keep typing to narrow it. Tap one and it becomes @Name.
const mentionsIn = t => [...new Set([...(t || "").matchAll(/\[@(?:\\.|[^\]\\\n]){1,60}\]\(@([A-Za-z0-9_-]{1,128})\)/g)].map(m => m[1]))];
// First names that are also everyday words only come up with a capital letter
const EVERYDAY = new Set("will grant hunter chase mark bill pat rich art frank guy jack ray rob miles wade chip gene dean drew max jay lane reed cliff dale glen rusty chance earl don sonny young august hope sky king price rocky major bishop parker gray grey cash brook carter mason taylor".split(" "));
function mentionAssist(el, keep, empty) {
  let pop = null, list = [], idx = 0, at = null, dismissed = null;
  const close = () => { if (pop) pop.remove(); pop = null; at = null; };
  const query = () => {
    const sel = getSelection(); if (!sel.rangeCount || !sel.isCollapsed) return null;
    const n = sel.anchorNode; if (!n || n.nodeType !== 3 || !el.contains(n)) return null;
    const before = n.nodeValue.slice(0, sel.anchorOffset);
    const m = /(?:^|[\s(])@([\p{L}'\-]{0,24}(?: [\p{L}'\-]{0,24})?)$/u.exec(before);
    if (m) return { node: n, end: sel.anchorOffset, start: sel.anchorOffset - m[1].length - 1, q: m[1].toLowerCase(), at: true };
    // No @ needed: a capitalized name (Mike, Mike C) brings up the men it could be. Keep typing and it goes away.
    // Lowercase works too, once the whole first name is there ("thanks mike"), so ordinary words never set it off
    const tries = [[/(?:^|[\s("'])(\p{Lu}[\p{L}'\-]{1,24} [\p{L}'\-]{0,24})$/u, false], [/(?:^|[\s("'])(\p{Lu}[\p{L}'\-]{1,24})$/u, false],
      [/(?:^|[\s("'])(\p{Ll}[\p{L}'\-]{1,24} [\p{L}'\-]{0,24})$/u, true], [/(?:^|[\s("'])(\p{Ll}[\p{L}'\-]{1,24})$/u, true]]
      .map(([re, exact]) => { const w = re.exec(before); return w && { w, exact }; }).filter(Boolean)
      .map(({ w, exact }) => ({ node: n, end: sel.anchorOffset, start: sel.anchorOffset - w[1].length, q: w[1].toLowerCase(), at: false, exact }))
      .filter(t => !(dismissed && dismissed.node === n && dismissed.start === t.start));
    return tries.length ? tries : null;
  };
  const choose = uid => {
    if (!at) return;
    const r = document.createRange(); r.setStart(at.node, at.start); r.setEnd(at.node, at.end);
    const sel = getSelection(); sel.removeAllRanges(); sel.addRange(r);
    const tag = h("span", { class: "cm-mention", contenteditable: "false", "data-uid": uid }, "@" + nameOf(uid));
    r.deleteContents(); r.insertNode(tag);
    const sp = document.createTextNode("\u00a0"); tag.after(sp);
    const r2 = document.createRange(); r2.setStart(sp, 1); r2.collapse(true); sel.removeAllRanges(); sel.addRange(r2);
    close(); keep(); empty(); el.focus();
  };
  const paint = () => {
    if (!pop) { pop = h("div", { class: "cm-mpop", role: "listbox" }); document.body.append(pop); }
    put(pop, list.map((uid, k) => h("button", { type: "button", role: "option", class: "cm-mopt" + (k === idx ? " on" : ""), "aria-selected": k === idx ? "true" : "false",
      onmousedown: e => { e.preventDefault(); choose(uid); } }, avatar(uid, 22), h("span", {}, nameOf(uid)))));
    const sel = getSelection(); const rr = sel.rangeCount ? sel.getRangeAt(0).getBoundingClientRect() : el.getBoundingClientRect();
    const box = el.getBoundingClientRect();
    const left = Math.min(Math.max(8, (rr.left || box.left) - 10), innerWidth - 248);
    const below = (rr.bottom || box.top + 24) + 6;
    pop.style.left = left + "px";
    pop.style.top = (below + pop.offsetHeight > innerHeight - 8 ? Math.max(8, (rr.top || box.top) - pop.offsetHeight - 6) : below) + "px";
  };
  const update = () => {
    const found = query();
    if (!found) return close();
    for (const q of [].concat(found)) { at = q; find(q); if (list.length) break; }
    if (!list.length) return close();
    idx = Math.min(idx, list.length - 1);
    paint();
  };
  const find = q => {
    const words = n => (n || "").toLowerCase().split(/\s+/);
    list = Object.keys(S.profiles).filter(uid => uid !== S.user.uid && S.profiles[uid] && S.profiles[uid].name)
      .filter(uid => {
        const nm = S.profiles[uid].name.toLowerCase();
        if (q.exact) {
          const [first, rest = null] = q.q.split(" "), fn = words(nm)[0];
          if (first !== fn || EVERYDAY.has(fn)) return false;
          return rest === null || words(nm).slice(1).some(w => w.startsWith(rest));
        }
        return (!q.q && q.at) || (q.q && (nm.startsWith(q.q) || words(nm).some(w => w.startsWith(q.q))));
      })
      .sort((a, b) => nameOf(a).localeCompare(nameOf(b))).slice(0, 8);
  };
  el.addEventListener("input", () => { idx = 0; update(); });
  el.addEventListener("keyup", e => { if (["ArrowLeft", "ArrowRight", "Home", "End"].includes(e.key)) update(); });
  el.addEventListener("blur", () => setTimeout(close, 120));
  el.addEventListener("keydown", e => {
    if (!pop) return;
    if (e.key === "ArrowDown") { e.preventDefault(); e.stopImmediatePropagation(); idx = (idx + 1) % list.length; paint(); }
    else if (e.key === "ArrowUp") { e.preventDefault(); e.stopImmediatePropagation(); idx = (idx - 1 + list.length) % list.length; paint(); }
    else if (e.key === "Tab" || (e.key === "Enter" && at && at.at)) { e.preventDefault(); e.stopImmediatePropagation(); choose(list[idx]); }
    else if (e.key === "Escape") { e.preventDefault(); if (at) dismissed = { node: at.node, start: at.start }; close(); }
    else if (e.key === "Enter") close();
  }, true);
}
// ---------------------------------------------------------------- NOTIFICATIONS
// When he posts, shares or comments, every other man in the group gets a note in his bell.
// A man he @mentions gets "mentioned you" instead. Messages show up in the bell on their own.
const plain = t => (t || "").replace(/\[@((?:\\.|[^\]\\\n]){1,60})\]\(@[A-Za-z0-9_-]+\)/g, "@$1").replace(/\[((?:\\.|[^\]\\\n])+)\]\((https:[^)]+)\)/g, "$1").replace(/\\(.)/g, "$1").replace(/\*\*|__|\*/g, "").replace(/\s+/g, " ").trim();
async function notify(kind, { text, href, where }) {
  try {
    const tagged = new Set(mentionsIn(text));
    const to = Object.keys(S.profiles).filter(uid => uid !== S.user.uid);
    tagged.forEach(uid => { if (!to.includes(uid) && uid !== S.user.uid) to.push(uid); });
    if (!to.length) return;
    const snip = plain(text).slice(0, 180);
    for (let i = 0; i < to.length; i += 400) {
      const b = writeBatch(db);
      to.slice(i, i + 400).forEach(uid => b.set(doc(gcol("notes", uid, "items")), {
        kind: tagged.has(uid) ? "mention" : kind, from: S.user.uid, at: serverTimestamp(), text: snip, href: href.slice(0, 240), where: (where || "").slice(0, 80), read: false
      }));
      await b.commit();
    }
  } catch (e) { /* a note that doesn't go out never blocks the post itself */ }
}
const spaceLabel = id => id === "toolbox" ? "the toolbox" : id === "general" ? "Base Camp" : ((SPACES.find(x => x.id === id) || {}).short || "a week's space");
// A book cover that doesn't give up: the cover found when it was shared, then Open Library by ISBN. If none load, a plain cover with the title on it.
function bookCover(it, small) {
  // Bookshop shows a purple placeholder for editions it has no picture of, so it isn't used here
  const tries = [];
  if (httpsOnly(it.cover)) tries.push(it.cover);
  if (it.isbn) tries.push(`https://covers.openlibrary.org/b/isbn/${it.isbn}-M.jpg?default=false`);
  const blank = () => h("div", { class: "cm-tb-cover blank" + (small ? " sm" : ""), "aria-hidden": "true" }, small ? null : h("span", {}, it.title || ""));
  let k = 0, looked = false;
  const img = h("img", { class: "cm-tb-cover" + (small ? " sm" : ""), alt: "", loading: "lazy" });
  // Out of covers for this edition? Look for another edition of the same book that has one.
  const another = async () => {
    if (looked || !it.title) return img.replaceWith(blank());
    looked = true;
    const u = await otherEditionCover(it.title, it.authors);
    if (u) img.src = u; else img.replaceWith(blank());
  };
  img.addEventListener("error", () => { k++; if (k < tries.length) img.src = tries[k]; else another(); });
  // Some covers load as a tiny placeholder instead of failing
  img.addEventListener("load", () => { if (img.naturalWidth < 20) img.dispatchEvent(new Event("error")); });
  if (tries.length) img.src = tries[0]; else another();
  return img;
}
// The main cover for a title and author, from any edition that has one. Remembered on this device.
const coverMemo = new Map();
function otherEditionCover(title, authors) {
  const key = "cairnCover:" + (title + "|" + (authors || "")).toLowerCase();
  if (coverMemo.has(key)) return coverMemo.get(key);
  const job = (async () => {
    try { const c = localStorage.getItem(key); if (c !== null) return c; } catch (e) {}
    let found = "";
    try {
      const q = "https://openlibrary.org/search.json?limit=5&fields=cover_i&title=" + encodeURIComponent(title.split(":")[0]) + (authors ? "&author=" + encodeURIComponent(authors.split(",")[0]) : "");
      const j = await (await fetch(q)).json();
      const d = (j.docs || []).find(x => x.cover_i);
      if (d) found = `https://covers.openlibrary.org/b/id/${Number(d.cover_i)}-M.jpg`;
    } catch (e) { return ""; }
    try { localStorage.setItem(key, found); } catch (e) {}
    return found;
  })();
  coverMemo.set(key, job);
  return job;
}
function bookLinks(it) {
  if (it.isbn) return h("span", { class: "cm-tb-links" },
    h("a", { class: "cm-tb-go", href: `https://bookshop.org/a/${BOOKSHOP_ID}/${it.isbn}`, target: "_blank", rel: "noopener" }, "Get it on Bookshop ↗"),
    AMAZON_TAG && it.isbn.startsWith("978") ? h("a", { class: "cm-tb-go", href: `https://www.amazon.com/dp/${isbn10(it.isbn)}?tag=${AMAZON_TAG}`, target: "_blank", rel: "noopener" }, "Amazon ↗") : null);
  return h("a", { class: "cm-tb-go", href: "https://bookshop.org/search?keywords=" + encodeURIComponent(((it.title || "") + " " + (it.authors || "")).trim()), target: "_blank", rel: "noopener" }, "Find it on Bookshop ↗");
}
// Bold, italic, underline buttons for any text box in the toolbox, with a live preview
function fmtBar(text, preview) {
  const wrap = mark => () => {
    const a = text.selectionStart, b = text.selectionEnd, v = text.value;
    const sel = v.slice(a, b) || "text";
    text.value = v.slice(0, a) + mark + sel + mark + v.slice(b);
    text.focus(); text.setSelectionRange(a + mark.length, a + mark.length + sel.length);
    text.dispatchEvent(new Event("input"));
  };
  if (preview && !text.isRich) { const paintP = () => put(preview, text.value.trim() ? richText(text.value) : null); text.addEventListener("input", paintP); paintP(); }
  return h("div", { class: "cm-tb-bar", role: "toolbar", "aria-label": "Formatting" },
    fmtButtons(text), h("small", {}, "Select words, then tap B, I or U."));
}
function fmtButtons(text) {
  if (text.isRich) {
    const cmd = (c, label, kid) => {
      const b = h("button", { type: "button", class: "cm-fmt-b", title: label, "aria-label": label, "aria-pressed": "false",
        onmousedown: e => e.preventDefault(),
        onclick: e => { e.preventDefault(); text.restore(); try { document.execCommand("styleWithCSS", false, false); } catch (x) {} document.execCommand(c); text.dispatchEvent(new Event("input")); paintOn(); } }, kid);
      b.dataset.cmd = c; return b;
    };
    // Link: select words, tap, paste the address. It's checked before it's added.
    const pop = h("div", { class: "cm-linkpop", hidden: true });
    const lurl = h("input", { type: "text", inputmode: "url", autocapitalize: "off", autocorrect: "off", spellcheck: "false", placeholder: "Paste or type the link" });
    const lcheck = h("p", { class: "cm-tb-check", role: "status" });
    let range = null;
    lurl.addEventListener("input", () => { const u = cleanUrl(lurl.value); put(lcheck, !lurl.value.trim() ? null : u ? [h("span", { class: "ok" }, "✓ "), siteOf(u)] : h("span", { class: "no" }, "That doesn't look like a full link yet.")); });
    const closePop = () => { pop.hidden = true; lurl.value = ""; put(lcheck); };
    const addLink = () => {
      const u = cleanUrl(lurl.value);
      if (!u) { put(lcheck, h("span", { class: "no" }, "That link doesn't look right. Try copying it straight from the address bar.")); return; }
      text.focus();
      const sel = getSelection(); sel.removeAllRanges(); if (range) sel.addRange(range);
      // The link always shows its own address, so nobody can dress one site up as another
      if (range && !range.collapsed) { range.collapse(false); sel.removeAllRanges(); sel.addRange(range); document.execCommand("insertText", false, " "); }
      const shown = u.replace(/^https:\/\//, "").replace(/\/$/, "");
      document.execCommand("insertHTML", false, `<a href="${u.replace(/"/g, "%22")}">${shown.replace(/[&<>]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" })[c])}</a>&nbsp;`);
      text.dispatchEvent(new Event("input")); closePop();
    };
    lurl.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); addLink(); } if (e.key === "Escape") closePop(); });
    put(pop, h("p", { class: "cm-linkpop-h" }, "Add a link"), lurl, lcheck, h("div", { class: "cm-tb-formrow" }, h("button", { type: "button", class: "cm-btn sm", onclick: addLink }, "Add link"), h("button", { type: "button", class: "cm-link", onclick: closePop }, "Cancel")));
    const linkBtn = h("button", { type: "button", class: "cm-fmt-b cm-fmt-link", title: "Link", "aria-label": "Add a link",
      onmousedown: e => e.preventDefault(),
      onclick: e => {
        e.preventDefault();
        if (!pop.hidden) return closePop();
        text.restore(); const sel = getSelection();
        range = sel.rangeCount && text.contains(sel.anchorNode) ? sel.getRangeAt(0).cloneRange() : null;
        const inLink = range && (range.startContainer.parentElement || {}).closest && range.startContainer.parentElement.closest("a");
        if (inLink && text.contains(inLink)) { inLink.replaceWith(...inLink.childNodes); text.dispatchEvent(new Event("input")); toast("Link removed"); return; }
        pop.hidden = false; lurl.focus();
      } });
    linkBtn.innerHTML = '<svg viewBox="0 0 24 24" width="17" height="17" aria-hidden="true"><path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.2 1.2M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.2-1.2" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>';
    const wrapEl = h("span", { class: "cm-fmt" }, cmd("bold", "Bold", h("b", {}, "B")), cmd("italic", "Italic", h("i", {}, "I")), cmd("underline", "Underline", h("u", {}, "U")), linkBtn, pop);
    const paintOn = () => wrapEl.querySelectorAll("button[data-cmd]").forEach(b => {
      let on = false;
      try {
        const node = getSelection().anchorNode, el = node && (node.nodeType === 1 ? node : node.parentElement);
        on = document.activeElement === text && text.contains(node) && document.queryCommandState(b.dataset.cmd);
        // A link is underlined by its look, not by U
        if (on && b.dataset.cmd === "underline" && el && el.closest("a") && !el.closest("u")) on = false;
      } catch (x) {}
      b.classList.toggle("on", on); b.setAttribute("aria-pressed", on ? "true" : "false");
    });
    document.addEventListener("selectionchange", () => { if (text.isConnected) paintOn(); });
    text.addEventListener("blur", () => setTimeout(paintOn, 0));
    return wrapEl;
  }
  const wrap = mark => e => {
    e.preventDefault();
    const a = text.selectionStart, b = text.selectionEnd, v = text.value;
    const sel = v.slice(a, b) || "text";
    text.value = v.slice(0, a) + mark + sel + mark + v.slice(b);
    text.focus(); text.setSelectionRange(a + mark.length, a + mark.length + sel.length);
    text.dispatchEvent(new Event("input"));
  };
  return h("span", { class: "cm-fmt" },
    h("button", { type: "button", class: "cm-fmt-b", title: "Bold", "aria-label": "Bold", onclick: wrap("**") }, h("b", {}, "B")),
    h("button", { type: "button", class: "cm-fmt-b", title: "Italic", "aria-label": "Italic", onclick: wrap("*") }, h("i", {}, "I")),
    h("button", { type: "button", class: "cm-fmt-b", title: "Underline", "aria-label": "Underline", onclick: wrap("__") }, h("u", {}, "U")));
}
// The card a shared link turns into, in a post or the toolbox
function linkCard(pv) {
  const yt = ytId(pv.url);
  const pic = yt ? `https://i.ytimg.com/vi/${yt}/hqdefault.jpg` : (httpsOnly(pv.thumb) ? pv.thumb : "");
  return h("a", { class: "cm-lcard", href: pv.url, target: "_blank", rel: "noopener noreferrer nofollow" },
    pic ? h("img", { src: pic, alt: "", loading: "lazy", onerror: e => e.target.remove() }) : null,
    h("span", { class: "cm-lcard-txt" },
      h("small", {}, linkKind(pv.url), " · ", pv.site || siteOf(pv.url)),
      pv.title ? h("b", {}, pv.title) : h("b", {}, pv.site || siteOf(pv.url)),
      pv.blurb ? h("span", {}, pv.blurb) : null));
}
const firstUrl = t => { const m = /((?:https?:\/\/|www\.)[^\s<>"']+)/i.exec(t || ""); return m ? cleanUrl(m[1].replace(/[.,!?)\]]+$/, "")) : ""; };
// Reactions and a folded-away comment thread under each toolbox card, same as posts
function tbSocial(it) {
  const ref = gdoc("toolbox", it.id);
  let cur = it, count = 0;
  const react = reactor(ref, () => cur);
  const reactBox = h("div");
  const toggle = h("button", { type: "button", class: "cm-talk cm-ctoggle" });
  const cwrap = h("div", { class: "cm-comments", hidden: !S.openComments.has("t_" + it.id) });
  const clist = h("div", { class: "cm-clist" });
  const label = () => cur.title || (cur.text || cur.note || cur.site || "").slice(0, 60);
  const sheet = () => openSheet({
    react, owner: cur.uid, text: cur.kind === "wisdom" ? (cur.text || "").replace(/\*\*|__|\*/g, "") : (cur.title || cur.url || ""),
    reply: () => { if (cwrap.hidden) toggle.click(); else cinput.focus(); },
    save: { key: "t_" + cur.id, item: { uid: cur.uid, text: label(), href: "#s=toolbox", label: "toolbox" } },
    report: { kind: "toolbox", where: "#s=toolbox" }
  });
  const paintToggle = () => paintTalk(toggle, count, !cwrap.hidden);
  toggle.addEventListener("click", () => { cwrap.hidden = !cwrap.hidden; cwrap.hidden ? S.openComments.delete("t_" + cur.id) : S.openComments.add("t_" + cur.id); paintToggle(); if (!cwrap.hidden) cinput.focus(); });
  const cinput = richEditor({ minRows: 1, max: 3000, placeholder: "Write a comment…" });
  const csend = h("button", { class: "cm-btn sm", type: "button", onclick: async () => {
    const t = cinput.value.trim(); if (!t) return;
    csend.disabled = true;
    try {
      const cref = await addDoc(gcol("toolbox", cur.id, "comments"), { uid: S.user.uid, text: t, createdAt: serverTimestamp(), reactions: {} }); cinput.value = ""; cinput.blur();
      notify("comment", { text: t, href: `#s=toolbox&p=${cur.id}&c=${cref.id}`, where: "the toolbox" });
    }
    catch (x) { toast(niceError(x)); }
    csend.disabled = false;
  } }, "Send");
  cwrap.append(clist, h("div", { class: "cm-cbox rich" }, avatar(S.user.uid, 30), h("div", { class: "cm-cbox-main" }, cinput, h("div", { class: "cm-cbox-tools" }, fmtButtons(cinput), emojiBtn(cinput), csend))));
  const cmap = new Map();
  const unsub = onSnapshot(query(gcol("toolbox", it.id, "comments"), orderBy("createdAt")), snap => {
    count = snap.size; paintToggle();
    const seen = new Set();
    snap.docs.forEach((d, i) => {
      seen.add(d.id);
      const c = { id: d.id, ...d.data() };
      let n = cmap.get(d.id);
      if (!n) { n = commentNode(it.id, c, () => "toolbox", () => cinput.focus(), ["toolbox", it.id, "comments"]); cmap.set(d.id, n); } else n.update(c);
      if (clist.children[i] !== n.el) clist.insertBefore(n.el, clist.children[i] || null);
    });
    for (const [cid, n] of cmap) if (!seen.has(cid)) { n.el.remove(); cmap.delete(cid); }
  }, () => {});
  const paintReact = () => put(reactBox, reactionBar(cur, react, sheet));
  const el = h("div", { class: "cm-tb-social" }, h("div", { class: "cm-social" }, reactBox, toggle), cwrap);
  paintReact(); paintToggle();
  return { el, stop: () => { unsub(); cmap.clear(); }, update(n) { cur = n; paintReact(); } };
}

// Edit what he shared: the wisdom itself and who it's from, or his note on a book or link
function tbEdit(card, it) {
  const isW = it.kind === "wisdom";
  const text = richEditor({ minRows: isW ? 3 : 2 }); text.value = isW ? (it.text || "") : (it.note || "");
  if (isW) text.classList.add("serif");
  const preview = null;
  const from = isW ? h("input", { type: "text", maxlength: 120, placeholder: "Who it's from. Leave blank if it's yours." }) : null;
  if (from) from.value = it.from || "";
  const err = h("p", { class: "cm-err", role: "status" });
  const back = () => card.replaceWith(tbCard(it));
  const btn = h("button", { class: "cm-btn sm", onclick: async () => {
    const t = text.value.trim();
    if (isW && !t) { err.textContent = "The idea can't be empty."; return; }
    btn.disabled = true;
    try { await updateDoc(gdoc("toolbox", it.id), isW ? { text: t, from: from.value.trim(), editedAt: serverTimestamp() } : { note: t, editedAt: serverTimestamp() }); toast("Updated ✓"); }
    catch (x) { err.textContent = niceError(x); btn.disabled = false; }
  } }, "Save");
  const form = h("div", { class: "cm-tb-form k-" + it.kind + " cm-tb-editing" },
    isW ? null : h("p", { class: "cm-tb-hint" }, it.kind === "book" ? `Your note on ${it.title}` : "Your note on this link"),
    fmtBar(text, preview), text, preview, from,
    h("div", { class: "cm-tb-formrow" }, btn, h("button", { class: "cm-link", onclick: back }, "Cancel")), err);
  card.replaceWith(form);
  text.focus();
}

function tbCard(it, opts = {}) {
  const who = opts.sharer || nameOf(it.uid);
  const tools = h("div", { class: "cm-tb-tools" });
  const mine = it.uid === S.user.uid;
  let card;
  if (!opts.library && !opts.preview && mine) tools.append(h("button", { class: "cm-link", onclick: () => tbEdit(card, it) }, "Edit"));
  if (!opts.library && (mine || S.admin)) tools.append(h("button", { class: "cm-link", onclick: async () => {
    if (!confirm("Take this out of the toolbox?")) return;
    try { await deleteDoc(gdoc("toolbox", it.id)); } catch (x) { toast(niceError(x)); }
  } }, "Remove"));
  const foot = h("p", { class: "cm-tb-by" }, it.kind === "wisdom" ? (it.from ? `From ${it.from} · shared by ${who}` : `From ${who}`) : `Shared by ${who}`,
    Number.isInteger(it.week) && it.week > 0 ? h("span", { class: "cm-tb-week" }, `Week ${String(it.week).padStart(2, "0")}`) : null,
    null);
  if (it.kind === "book") return card = h("article", { "data-pid": it.id, class: "cm-tb-card k-book" },
    opts.noCover ? null : bookCover(it),
    h("div", { class: "cm-tb-body" },
      h("h3", {}, it.title), it.authors ? h("p", { class: "cm-tb-auth" }, it.authors) : null,
      it.blurb ? h("p", { class: "cm-tb-blurb" }, it.blurb) : null,
      it.note ? h("p", { class: "cm-tb-note" }, richText(it.note)) : null, editedLine(it.editedAt),
      foot, h("div", { class: "cm-tb-row" }, bookLinks(it), tools)), opts.social ? opts.social.el : null);
  if (it.kind === "wisdom") return card = h("article", { "data-pid": it.id, class: "cm-tb-card k-wisdom" },
    h("p", { class: "cm-tb-quote" }, richText(it.text || "")), editedLine(it.editedAt), foot, h("div", { class: "cm-tb-row" }, tools), opts.social ? opts.social.el : null);
  const yt = ytId(it.url);
  const pic = yt ? `https://i.ytimg.com/vi/${yt}/hqdefault.jpg` : (httpsOnly(it.thumb) ? it.thumb : "");
  return card = h("article", { "data-pid": it.id, class: "cm-tb-card k-link" },
    pic ? h("a", { href: it.url, target: "_blank", rel: "noopener", class: "cm-tb-thumb" }, h("img", { src: pic, alt: "", loading: "lazy", onerror: e => e.target.parentNode.remove() })) : null,
    h("div", { class: "cm-tb-body" },
      h("p", { class: "cm-tb-kind" }, linkKind(it.url), h("span", {}, " · " + (it.site || siteOf(it.url)))),
      it.title ? h("h3", {}, it.title) : null,
      it.blurb ? h("p", { class: "cm-tb-blurb" }, it.blurb) : null,
      it.note ? h("p", { class: "cm-tb-note" }, richText(it.note)) : null, editedLine(it.editedAt),
      foot, h("div", { class: "cm-tb-row" }, h("a", { class: "cm-tb-go", href: it.url, target: "_blank", rel: "noopener" }, "Open ↗"), tools)), opts.social ? opts.social.el : null);
}

// A title, a line and a picture for a shared link. Microlink's free tier, no account. If it's busy, the link still saves.
async function linkMeta(u) {
  if (ytId(u)) return {};
  try {
    const ctl = new AbortController(); const t = setTimeout(() => ctl.abort(), 5000);
    const r = await fetch("https://api.microlink.io/?url=" + encodeURIComponent(u), { signal: ctl.signal });
    clearTimeout(t);
    const j = await r.json(); const d = (j && j.data) || {};
    const img = ((d.image && d.image.url) || "").replace(/^http:\/\//, "https://");
    const clip = (x, n) => (x || "").replace(/\s+/g, " ").trim().slice(0, n);
    return { title: clip(d.title, 300), blurb: clip(d.description, 300), thumb: httpsOnly(img) && img.length <= 600 ? img : "" };
  } catch (e) { return {}; }
}

// Book lookup for the toolbox. Open Library first (free, no key), Google Books if that comes up short.
// The Bookshop link is built from the ISBN, so it carries Jason's affiliate code no matter where the match came from.
const bookCache = new Map();
async function searchBooks(term) {
  const key = term.toLowerCase();
  if (bookCache.has(key)) return bookCache.get(key);
  const trim = t => t.length > 320 ? t.slice(0, 317).replace(/\s+\S*$/, "") + "…" : t;
  const fromOpenLibrary = async () => {
    const r = await fetch("https://openlibrary.org/search.json?limit=8&fields=title,subtitle,author_name,isbn,cover_i,edition_count&q=" + encodeURIComponent(term));
    if (!r.ok) throw new Error(r.status);
    const j = await r.json();
    return (j.docs || []).map(d => {
      const isbn = (d.isbn || []).map(x => x.replace(/\D/g, "")).find(x => x.length === 13 && /^97[89]/.test(x)) || "";
      return { title: ((d.title || "") + (d.subtitle ? ": " + d.subtitle : "")).slice(0, 300), authors: (d.author_name || []).slice(0, 3).join(", ").slice(0, 300), cover: d.cover_i ? `https://covers.openlibrary.org/b/id/${Number(d.cover_i)}-M.jpg` : "", isbn, blurb: "" };
    }).filter(b => b.title);
  };
  const fromGoogle = async () => {
    const r = await fetch("https://www.googleapis.com/books/v1/volumes?maxResults=6&printType=books&q=" + encodeURIComponent(term));
    if (!r.ok) throw new Error(r.status);
    const j = await r.json();
    return (j.items || []).map(v => {
      const i = v.volumeInfo || {};
      const isbn = (((i.industryIdentifiers || []).find(x => x.type === "ISBN_13") || {}).identifier || "").replace(/\D/g, "");
      let cover = ((i.imageLinks || {}).thumbnail || (i.imageLinks || {}).smallThumbnail || "").replace(/^http:\/\//, "https://");
      if (!/^https:\/\/books\.google(usercontent)?\.com\//.test(cover)) cover = "";
      const blurb = (i.description || "").replace(/<[^>]+>/g, "").replace(/\s+/g, " ").trim();
      return { title: ((i.title || "") + (i.subtitle ? ": " + i.subtitle : "")).slice(0, 300), authors: (i.authors || []).join(", ").slice(0, 300), cover: cover.slice(0, 600), isbn: isbn.length === 13 ? isbn : "", blurb: trim(blurb) };
    }).filter(b => b.title);
  };
  let books = [], failed = 0;
  try { books = await fromOpenLibrary(); } catch (e) { failed++; }
  // Books with an ISBN first: those get the affiliate link and a cover
  if (books.filter(b => b.isbn).length < 2) { try { const g = await fromGoogle(); books = [...books, ...g]; } catch (e) { failed++; } }
  const seen = new Set();
  books = books.sort((a, b) => (!!b.isbn - !!a.isbn) || (!!b.cover - !!a.cover))
    .filter(b => { const k = (b.title + "|" + b.authors).toLowerCase(); if (seen.has(k)) return false; seen.add(k); return true; }).slice(0, 5);
  const out = { books, failed: !books.length && failed > 0 };
  if (books.length) bookCache.set(key, out);
  return out;
}

function tbForm(kind, done) {
  const err = h("p", { class: "cm-err", role: "status" });
  const save = async (data, btn) => {
    btn.disabled = true; err.textContent = "";
    const wk = S.group.finishedAt ? 0 : Math.min(weekNow(), weekSpaces().length);
    try {
      const tref = await addDoc(gcol("toolbox"), { kind, uid: S.user.uid, createdAt: serverTimestamp(), ...data, ...(wk >= 1 ? { week: wk } : {}) }); toast("In the toolbox ✓"); done();
      const what = kind === "book" ? `a book: ${data.title || ""}` : kind === "link" ? (data.title || data.site || "a link") : "";
      notify("toolbox", { text: kind === "wisdom" ? (data.text || "") : (what + (data.note ? " · " + data.note : "")), href: `#s=toolbox&p=${tref.id}`, where: "the toolbox" });
    }
    catch (x) { err.textContent = niceError(x); btn.disabled = false; }
  };
  if (kind === "wisdom") {
    const text = richEditor({ minRows: 3, placeholder: "The idea, in your own words. A line that stuck, a lesson, something someone told you." });
    text.classList.add("serif");
    const preview = null;
    const bar = fmtBar(text);
    const from = h("input", { type: "text", maxlength: 120, placeholder: "Who it's from. Leave blank if it's yours." });
    const btn = h("button", { class: "cm-btn sm", onclick: () => { const t = text.value.trim(); if (!t) { err.textContent = "Write the idea first."; return; } save({ text: t, from: from.value.trim() }, btn); } }, "Add to the toolbox");
    return h("div", { class: "cm-tb-form k-wisdom" }, bar, text, preview, from, h("div", { class: "cm-tb-formrow" }, btn, h("button", { class: "cm-link", onclick: done }, "Cancel")), err);
  }
  if (kind === "link") {
    const url = h("input", { type: "text", inputmode: "url", autocapitalize: "off", autocorrect: "off", spellcheck: "false", maxlength: 600, placeholder: "Paste or type the link, like www.example.com" });
    const check = h("p", { class: "cm-tb-check", role: "status" });
    const note = richEditor({ minRows: 2, placeholder: "What it is, and why it helped you." });
    url.addEventListener("input", () => {
      const u = cleanUrl(url.value);
      put(check, !url.value.trim() ? null : u ? [h("span", { class: "ok" }, "✓ "), linkKind(u), " · ", siteOf(u)] : h("span", { class: "no" }, "Keep going. That doesn't look like a full link yet."));
    });
    const btn = h("button", { class: "cm-btn sm", onclick: async () => {
      const u = cleanUrl(url.value);
      if (!u) { err.textContent = "That link doesn't look right. Try copying it straight from the address bar."; return; }
      btn.disabled = true; btn.textContent = "Adding…";
      const meta = await linkMeta(u);
      btn.textContent = "Add to the toolbox"; btn.disabled = false;
      save({ url: u, site: siteOf(u), note: note.value.trim(), ...meta }, btn);
    } }, "Add to the toolbox");
    return h("div", { class: "cm-tb-form k-link" }, url, check, fmtBar(note), note, h("div", { class: "cm-tb-formrow" }, btn, h("button", { class: "cm-link", onclick: done }, "Cancel")), err);
  }
  // A book: start typing, pick it from the list, say why it mattered
  const q = h("input", { type: "text", maxlength: 200, placeholder: "Start typing a title or author", autocomplete: "off", role: "combobox", "aria-autocomplete": "list" });
  const results = h("div", { class: "cm-tb-results", role: "listbox" });
  const note = richEditor({ minRows: 2, placeholder: "Why it mattered to you (optional)" });
  const picked = h("div", { class: "cm-tb-picked" });
  let choice = null, seq = 0, timer = 0;
  const shareBtn = h("button", { class: "cm-btn sm", onclick: () => choice && save({ title: choice.title, authors: choice.authors, cover: choice.cover, isbn: choice.isbn, blurb: choice.blurb, note: note.value.trim() }, shareBtn) }, "Add to the toolbox");
  const pick = b => {
    choice = b; put(results); q.value = b.title;
    put(picked, tbCard({ ...b, kind: "book", uid: S.user.uid }, { preview: true }), fmtBar(note), note,
      h("div", { class: "cm-tb-formrow" }, shareBtn, h("button", { class: "cm-link", onclick: () => { choice = null; put(picked); q.focus(); } }, "Pick a different one")));
    picked.querySelectorAll(".cm-tb-tools").forEach(t => t.remove());
  };
  const run = async (term, typed) => {
    const my = ++seq;
    if (!typed) put(results, h("p", { class: "cm-empty" }, "Looking…"));
    const { books, failed } = await searchBooks(term);
    if (my !== seq || choice) return;
    const manual = h("button", { class: "cm-link", onclick: () => pick({ title: term.slice(0, 300), authors: "", cover: "", isbn: "", blurb: "" }) }, "Not in the list? Share it as you typed it");
    put(results, books.length ? books.map(b => h("button", { class: "cm-tb-hit", role: "option", onclick: () => pick(b) },
      bookCover(b, true),
      h("span", {}, h("b", {}, b.title), b.authors ? h("small", {}, b.authors) : null))) : (typed ? null : h("p", { class: "cm-empty" }, failed ? "Couldn't reach the book search just now. Try again in a moment." : "Couldn't find that one. Try the exact title.")), (books.length || !typed) ? manual : null);
  };
  q.addEventListener("input", () => {
    clearTimeout(timer); choice = null; put(picked);
    const term = q.value.trim();
    if (term.length < 3) { seq++; put(results); return; }
    timer = setTimeout(() => run(term, true), 350);
  });
  q.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); clearTimeout(timer); const t = q.value.trim(); if (t) run(t, false); } });
  return h("div", { class: "cm-tb-form k-book" }, q, results, picked, h("button", { class: "cm-link", onclick: done }, "Cancel"), err);
}

// A book standing on the shelf: its cover, or a spine with the title running up it
function shelfBook(it, on, pick) {
  const b = h("button", { type: "button", class: "cm-shelf-book" + (on ? " on" : ""), "aria-pressed": on ? "true" : "false", "aria-label": it.title + (it.authors ? " by " + it.authors : ""), onclick: pick });
  const cov = bookCover(it);
  if (cov.classList.contains("blank")) { put(cov, h("span", { class: "cm-spine-t" }, it.title || "")); cov.classList.add("spine"); }
  const watch = new MutationObserver(() => { const bl = b.querySelector(".cm-tb-cover.blank:not(.spine)"); if (bl) { put(bl, h("span", { class: "cm-spine-t" }, it.title || "")); bl.classList.add("spine"); } });
  watch.observe(b, { childList: true, subtree: true });
  b.append(cov);
  return b;
}
// How many books fit on one shelf at this screen width (book 88px + 10px gap, inside the case's padding)
function perShelf() {
  const main = document.querySelector(".cm-main") || document.body;
  const w = Math.min(main.clientWidth || innerWidth, 1100) - 18 - 24 - 12;
  return Math.max(2, Math.floor((w + 10) / 98));
}
function renderToolbox() {
  const chips = spaceChips("toolbox");
  const formBox = h("div", {});
  const adds = h("div", { class: "cm-tb-adds" });
  const open = kind => { put(adds); put(formBox, tbForm(kind, close)); formBox.scrollIntoView({ block: "nearest", behavior: "smooth" }); };
  const close = () => { put(formBox); put(adds, addBtns()); };
  const addBtns = () => [["book", "A book"], ["wisdom", "Wisdom"], ["link", "A link"]].map(([k, l]) => h("button", { class: "cm-tb-add k-" + k, onclick: () => open(k) }, h("b", { "aria-hidden": "true" }, "+"), " ", l));
  put(adds, addBtns());
  const shelf = h("div", {});
  shell("spaces", h("div", { class: "cm-main cm-tb-page" }, chips,
    h("header", { class: "cm-space-head" },
      h("p", { class: "eyebrow" }, "Shared by the group"), h("h1", {}, "The ", h("em", {}, "toolbox")),
      h("p", { class: "cm-lead" }, "Take what works, and leave the rest here. You might need it later, or the man next to you might need it now.")),
    adds, formBox, shelf));
  setTimeout(() => { const on = chips.querySelector(".on"); if (on) on.scrollIntoView({ inline: "center", block: "nearest" }); }, 0);
  let items = [], picked = S.focus && S.focus.p ? S.focus.p : null;
  const socials = new Map();
  S.viewUnsubs.push(() => { socials.forEach(n => n.stop()); socials.clear(); });
  // Section heads in the site's voice: a small copper line and label, then the serif title
  const head = (kicker, title, n, word, words) => h("div", { class: "cm-tb-sech" },
    h("div", {}, h("p", { class: "eyebrow cm-tb-kick" }, kicker), h("h2", {}, title)),
    n ? h("small", {}, `${n} ${n === 1 ? word : words}`) : null);
  const ghost = (k, text) => h("button", { type: "button", class: "cm-tb-ghost k-" + k, onclick: () => open(k) }, h("span", { class: "cm-tb-ghost-in" }, text));
  const paint = () => {
    const live = new Set(items.map(i => i.id));
    for (const [id, n] of socials) if (!live.has(id)) { n.stop(); socials.delete(id); }
    items.forEach(it => { const n = socials.get(it.id); if (n) n.update(it); else socials.set(it.id, tbSocial(it)); });
    const by = k => items.filter(i => i.kind === k);
    const card = it => tbCard(it, { social: socials.get(it.id) });

    // The library: one bookcase. When a shelf fills up, the next book starts a new shelf below.
    const books = by("book");
    if (!books.find(x => x.id === picked)) picked = books[0] ? books[0].id : null;
    const pickedItem = books.find(x => x.id === picked);
    const per = perShelf();
    const rows = []; for (let i = 0; i < books.length; i += per) rows.push(books.slice(i, i + per));
    const detail = pickedItem ? tbCard(pickedItem, { social: socials.get(pickedItem.id), noCover: true }) : null;
    if (detail) detail.classList.add("cm-shelf-detail");
    const shelfRow = list => h("div", { class: "cm-shelf" + (picked ? " has-pick" : "") },
      h("div", { class: "cm-shelf-row" }, list.map(it => shelfBook(it, picked === it.id, () => { picked = picked === it.id ? null : it.id; paint(); }))),
      h("div", { class: "cm-shelf-plank", "aria-hidden": "true" }));
    const caseEl = h("div", { class: "cm-bookcase" },
      books.length ? rows.flatMap(list => [shelfRow(list), list.includes(pickedItem) ? detail : null])
        : h("div", { class: "cm-shelf" }, h("div", { class: "cm-shelf-row" }, ghost("book", "First book goes here")), h("div", { class: "cm-shelf-plank", "aria-hidden": "true" })));
    const library = h("section", { class: "cm-tb-sec k-book" }, head("Books passed along", ["The ", h("em", {}, "library")], books.length, "book", "books"),
      books.length ? h("p", { class: "cm-tb-secnote cm-shelf-hint" }, "Tap a book to open it.") : null,
      caseEl);

    const wis = by("wisdom");
    const wisdom = h("section", { class: "cm-tb-sec k-wisdom" }, head("In our own words", h("em", {}, "Wisdom"), wis.length, "stone", "stones"),
      h("div", { class: "cm-tb-grid" }, wis.map(card), wis.length ? null : ghost("wisdom", "First stone goes here")));

    const lks = by("link");
    const links = h("section", { class: "cm-tb-sec k-link" }, head("Podcasts, videos, articles", ["Listen, watch, ", h("em", {}, "read")], lks.length, "link", "links"),
      h("div", { class: "cm-tb-list" }, lks.map(card), lks.length ? null : ghost("link", "First link goes here")));
    put(shelf, library, wisdom, links);
  };
  S.viewUnsubs.push(onSnapshot(gcol("toolbox"), snap => { items = snap.docs.map(d => ({ id: d.id, ...d.data() })).sort((a, b) => tsMs(b.createdAt) - tsMs(a.createdAt)); paint(); }, err => put(shelf, h("p", { class: "cm-err" }, niceError(err)))));
  // Re-shelve when the screen width changes how many books fit on a shelf
  let lastPer = perShelf();
  const onResize = () => { const n = perShelf(); if (n !== lastPer) { lastPer = n; paint(); } };
  addEventListener("resize", onResize); S.viewUnsubs.push(() => removeEventListener("resize", onResize));
  shelf.setAttribute("data-needs-profiles", ""); shelf.addEventListener("profiles", paint);
}

// ---------------------------------------------------------------- SURVEY (anonymous, after the last week)
function paintSurveyBanner() {
  const el = document.getElementById("cm-svbanner");
  if (!el) return;
  const show = S.surveyOpen && S.doneLoaded && !S.surveyDone && !S.admin && location.hash !== "#s=survey";
  put(el, show ? h("a", { class: "cm-svbanner", href: "#s=survey" }, h("span", {}, h("b", {}, "You made it to the finish!! "), "Add your stone and help build the trail for the next group."), h("i", { "aria-hidden": "true" }, "→")) : null);
}
function maybeNudge() {
  if (S.admin || !S.surveyOpen || !S.doneLoaded || S.surveyDone || !S.nudgeAt) return;
  let seen = 0; try { seen = +localStorage.getItem("cairnNudge:" + S.gid) || 0; } catch (e) {}
  if (S.nudgeAt <= seen || document.querySelector(".cm-nudge")) return;
  const close = () => { try { localStorage.setItem("cairnNudge:" + S.gid, String(S.nudgeAt)); } catch (e) {} box.remove(); };
  const box = h("div", { class: "cm-nudge", role: "dialog", "aria-label": "A note from Jason" },
    h("div", { class: "cm-nudge-card" },
      h("p", { class: "eyebrow" }, "A note from Jason"),
      h("h2", {}, "Got five minutes?"),
      h("p", {}, "If you haven't added your stone yet, I'd love to hear how the trail went. It's anonymous, and it helps the next group of men."),
      h("div", { class: "cm-weekbtns" },
        h("a", { class: "cm-btn sm", href: "#s=survey", onclick: close }, "Add my stone"),
        h("button", { class: "cm-ghost", onclick: close }, "Later"))));
  document.body.append(box);
}
// ---------------------------------------------------------------- THE STONE (end of the survey)
const PILE = [
  "M83.54,85.83 L83.46,86.59 L83.25,87.35 L82.88,88.11 L82.35,88.87 L81.62,89.61 L80.69,90.33 L79.56,91.03 L78.27,91.69 L76.83,92.33 L75.28,92.92 L73.65,93.49 L71.97,94.04 L70.26,94.57 L68.52,95.10 L66.74,95.63 L64.91,96.16 L62.99,96.68 L60.97,97.19 L58.83,97.67 L56.56,98.10 L54.17,98.46 L51.68,98.72 L49.14,98.88 L46.58,98.92 L44.07,98.85 L41.65,98.65 L39.37,98.35 L37.25,97.96 L35.30,97.51 L33.51,97.01 L31.85,96.50 L30.30,95.97 L28.82,95.46 L27.36,94.95 L25.91,94.45 L24.45,93.96 L22.99,93.45 L21.56,92.92 L20.20,92.36 L18.94,91.76 L17.83,91.12 L16.92,90.44 L16.23,89.72 L15.78,88.97 L15.58,88.20 L15.61,87.50 L15.85,86.80 L16.26,86.09 L16.82,85.39 L17.51,84.70 L18.31,84.01 L19.22,83.33 L20.25,82.65 L21.42,81.99 L22.75,81.34 L24.26,80.72 L25.96,80.14 L27.85,79.61 L29.91,79.15 L32.13,78.76 L34.46,78.44 L36.86,78.21 L39.28,78.05 L41.68,77.95 L44.04,77.89 L46.34,77.87 L48.58,77.85 L50.78,77.84 L52.96,77.82 L55.15,77.78 L57.38,77.74 L59.68,77.70 L62.03,77.67 L64.43,77.68 L66.86,77.75 L69.25,77.88 L71.57,78.09 L73.75,78.39 L75.74,78.78 L77.50,79.26 L79.00,79.80 L80.24,80.40 L81.23,81.04 L81.98,81.71 L82.55,82.40 L82.95,83.09 L83.24,83.78 L83.43,84.46 L83.53,85.15 Z",
  "M78.92,67.88 L78.67,68.58 L78.18,69.24 L77.46,69.86 L76.55,70.43 L75.52,70.95 L74.41,71.42 L73.25,71.86 L72.07,72.27 L70.90,72.67 L69.74,73.05 L68.58,73.43 L67.40,73.80 L66.17,74.16 L64.90,74.50 L63.54,74.81 L62.11,75.08 L60.59,75.29 L59.00,75.44 L57.35,75.54 L55.65,75.57 L53.94,75.54 L52.21,75.47 L50.48,75.35 L48.75,75.20 L47.03,75.01 L45.30,74.81 L43.57,74.57 L41.84,74.30 L40.12,73.99 L38.42,73.64 L36.78,73.23 L35.22,72.76 L33.78,72.23 L32.49,71.65 L31.40,71.02 L30.51,70.35 L29.84,69.65 L29.38,68.95 L29.10,68.25 L28.96,67.56 L28.93,66.89 L28.96,66.25 L29.00,65.62 L29.04,65.01 L29.04,64.39 L29.01,63.84 L28.96,63.27 L28.93,62.69 L28.96,62.10 L29.08,61.51 L29.35,60.91 L29.80,60.34 L30.44,59.79 L31.29,59.29 L32.34,58.84 L33.57,58.45 L34.95,58.12 L36.46,57.86 L38.05,57.65 L39.69,57.50 L41.37,57.38 L43.07,57.30 L44.78,57.25 L46.50,57.23 L48.23,57.24 L49.97,57.28 L51.72,57.36 L53.48,57.48 L55.22,57.66 L56.93,57.89 L58.59,58.17 L60.18,58.51 L61.69,58.89 L63.12,59.31 L64.45,59.75 L65.71,60.21 L66.92,60.68 L68.09,61.14 L69.25,61.61 L70.42,62.08 L71.61,62.56 L72.81,63.05 L74.01,63.57 L75.17,64.11 L76.26,64.69 L77.22,65.30 L78.01,65.93 L78.57,66.58 L78.88,67.23 Z",
  "M66.90,46.35 L67.06,46.93 L67.03,47.53 L66.82,48.13 L66.45,48.73 L65.93,49.31 L65.30,49.88 L64.58,50.42 L63.80,50.93 L62.98,51.43 L62.13,51.91 L61.25,52.36 L60.35,52.81 L59.42,53.24 L58.45,53.65 L57.44,54.03 L56.37,54.39 L55.26,54.71 L54.11,54.98 L52.92,55.21 L51.71,55.39 L50.49,55.53 L49.27,55.62 L48.07,55.69 L46.87,55.73 L45.68,55.75 L44.49,55.77 L43.29,55.78 L42.08,55.78 L40.84,55.77 L39.59,55.73 L38.33,55.66 L37.08,55.54 L35.87,55.37 L34.73,55.12 L33.70,54.81 L32.79,54.42 L32.05,53.97 L31.47,53.47 L31.06,52.92 L30.81,52.35 L30.70,51.76 L30.70,51.17 L30.77,50.60 L30.90,50.03 L31.04,49.48 L31.19,49.00 L31.33,48.52 L31.46,48.04 L31.61,47.56 L31.78,47.07 L32.00,46.57 L32.29,46.07 L32.68,45.57 L33.19,45.07 L33.80,44.58 L34.54,44.11 L35.37,43.66 L36.30,43.25 L37.30,42.86 L38.36,42.50 L39.46,42.16 L40.60,41.85 L41.76,41.56 L42.96,41.29 L44.18,41.04 L45.43,40.82 L46.70,40.63 L48.00,40.48 L49.31,40.38 L50.61,40.33 L51.89,40.35 L53.12,40.44 L54.29,40.58 L55.37,40.79 L56.37,41.04 L57.28,41.34 L58.11,41.65 L58.88,41.98 L59.61,42.31 L60.32,42.63 L61.03,42.95 L61.75,43.25 L62.51,43.56 L63.28,43.88 L64.05,44.21 L64.80,44.57 L65.50,44.96 L66.10,45.39 L66.58,45.85 Z",
  "M61.64,34.12 L61.56,34.55 L61.44,34.98 L61.30,35.41 L61.14,35.83 L60.95,36.26 L60.74,36.69 L60.49,37.12 L60.19,37.54 L59.83,37.94 L59.40,38.33 L58.89,38.68 L58.31,38.98 L57.65,39.22 L56.93,39.40 L56.16,39.52 L55.36,39.57 L54.55,39.57 L53.74,39.52 L52.95,39.43 L52.18,39.32 L51.44,39.19 L50.72,39.07 L50.02,38.95 L49.32,38.84 L48.61,38.73 L47.90,38.62 L47.17,38.50 L46.44,38.37 L45.70,38.20 L44.97,38.00 L44.26,37.76 L43.59,37.47 L42.96,37.14 L42.40,36.78 L41.89,36.38 L41.46,35.96 L41.08,35.52 L40.76,35.07 L40.50,34.61 L40.27,34.15 L40.08,33.69 L39.94,33.22 L39.83,32.76 L39.77,32.29 L39.76,31.82 L39.82,31.40 L39.95,31.00 L40.17,30.61 L40.46,30.24 L40.83,29.90 L41.28,29.59 L41.78,29.31 L42.32,29.07 L42.89,28.85 L43.48,28.65 L44.06,28.46 L44.63,28.28 L45.20,28.09 L45.76,27.90 L46.34,27.70 L46.93,27.50 L47.55,27.31 L48.21,27.12 L48.91,26.97 L49.65,26.85 L50.44,26.77 L51.24,26.76 L52.07,26.80 L52.88,26.91 L53.68,27.08 L54.44,27.30 L55.16,27.56 L55.83,27.86 L56.45,28.18 L57.03,28.52 L57.57,28.86 L58.08,29.20 L58.56,29.54 L59.03,29.89 L59.49,30.23 L59.92,30.59 L60.32,30.95 L60.69,31.33 L61.01,31.71 L61.27,32.11 L61.47,32.51 L61.61,32.92 L61.67,33.32 L61.68,33.72 Z"
];
const PEBBLE = "M59.82,21.60 L59.83,22.18 L59.64,22.74 L59.25,23.27 L58.68,23.76 L57.95,24.19 L57.10,24.57 L56.17,24.89 L55.19,25.16 L54.17,25.37 L53.14,25.52 L52.08,25.62 L51.00,25.66 L49.90,25.65 L48.78,25.58 L47.67,25.45 L46.59,25.25 L45.58,24.99 L44.68,24.66 L43.92,24.26 L43.32,23.81 L42.91,23.30 L42.66,22.76 L42.58,22.18 L42.62,21.60 L42.78,20.89 L43.02,20.21 L43.36,19.56 L43.78,18.97 L44.30,18.44 L44.94,17.98 L45.70,17.58 L46.59,17.26 L47.59,17.01 L48.69,16.82 L49.83,16.70 L51.00,16.65 L52.14,16.66 L53.23,16.75 L54.25,16.91 L55.19,17.15 L56.05,17.47 L56.84,17.87 L57.56,18.35 L58.22,18.90 L58.80,19.52 L59.28,20.19 L59.63,20.89 Z";
// The pile, with his stone on top. When "fall" is true, a glow blooms, his stone drops into it and settles.
function stoneScene(fall) {
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const box = document.createElement("div");
  box.className = "sv-cairn" + (fall && !reduce ? " fall" : "") + (fall && reduce ? " calm" : "");
  box.setAttribute("aria-hidden", "true");
  box.innerHTML = `<svg viewBox="-10 -38 120 140" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <radialGradient id="svGlow"><stop offset="0" stop-color="#F3C99A" stop-opacity=".95"/><stop offset=".35" stop-color="#D9A27A" stop-opacity=".45"/><stop offset="1" stop-color="#B0713E" stop-opacity="0"/></radialGradient>
      <linearGradient id="svNew" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F1E4CC"/><stop offset="1" stop-color="#C9A27A"/></linearGradient>
    </defs>
    <circle class="sv-glow" cx="51" cy="20" r="34" fill="url(#svGlow)"/>
    <g class="sv-pile">${PILE.map(d => `<path d="${d}"/>`).join("")}</g>
    <ellipse class="sv-dust" cx="51" cy="27.6" rx="11" ry="1.6"/>
    <g class="sv-drop"><g transform="translate(0,1.6)"><path class="sv-new" d="${PEBBLE}" fill="url(#svNew)"/></g></g>
  </svg>`;
  if (fall && !reduce && navigator.vibrate) setTimeout(() => { try { navigator.vibrate(12); } catch (e) {} }, 1500);
  return box;
}

function renderSurvey() {
  const tpl = document.getElementById("sv-tpl");
  const wrap = h("div", { class: "cm-sv" });
  const head = h("header", { class: "cm-space-head" },
    h("p", { class: "eyebrow" }, "The finish"),
    h("h1", {}, "Add your ", h("em", {}, "stone.")),
    h("p", { class: "cm-lead" }, "Every cairn is built by the people who passed through before. Tell me what worked, what didn't and what you'd change, and the next group walks a better trail because of you."));
  shell("spaces", h("div", { class: "cm-main" }, spaceChips("survey"), head,
    S.admin ? h("div", { class: "cm-note" }, h("p", {}, S.surveyOpen ? "This is what the guys see. It's a preview for you, so the button won't send anything." : "Only you can see this for now. Open it for the group from the Host tab after the last week.")) : null,
    wrap));
  setTimeout(() => { const on = document.querySelector(".cm-spaces .on"); if (on) on.scrollIntoView({ inline: "center", block: "nearest" }); }, 0);
  // The moment: his stone lands right where he's looking. Nothing scrolls.
  // Behind it, the page quietly becomes the thank-you, already at the top.
  const celebrate = () => {
    const card = h("div", { class: "sv-done fresh" }, stoneScene(true),
      h("h2", {}, "Your stone's on the ", h("em", {}, "stack.")),
      h("p", {}, "Thank you, brother. The men who walk this next will be better for it."),
      h("p", { class: "sv-sign" }, "With love, Jason"));
    const close = h("button", { class: "cm-ghost sv-moment-close", type: "button" }, "Back to the group");
    const veil = h("div", { class: "sv-moment", role: "dialog", "aria-label": "Your stone is laid" }, card, close);
    document.body.append(veil);
    document.documentElement.classList.add("sv-hold");
    setTimeout(() => { thanks(false); window.scrollTo(0, 0); }, 600);
    close.addEventListener("click", () => {
      veil.classList.add("out");
      document.documentElement.classList.remove("sv-hold");
      setTimeout(() => veil.remove(), 500);
    });
  };
  const thanks = fall => put(wrap, h("div", { class: "sv-done" + (fall ? " fresh" : "") },
    stoneScene(fall),
    h("h2", {}, "Your stone's on the ", h("em", {}, "stack.")),
    h("p", {}, "Thank you, brother. The men who walk this next will be better for it."),
    h("p", { class: "sv-sign" }, "With love, Jason")));
  if (S.surveyDone && !S.admin) return thanks();
  wrap.append(tpl.content.cloneNode(true));
  const form = wrap.querySelector(".sv-form"), err = wrap.querySelector(".sv-err"), btn = wrap.querySelector(".sv-btn");
  const rates = {};
  wrap.querySelectorAll(".sv-rate").forEach(q => {
    const name = q.dataset.name, btns = q.querySelectorAll("[data-v]");
    const paint = () => btns.forEach(b => {
      const v = +b.dataset.v, cur = rates[name];
      b.classList.toggle("on", cur != null && (v === 0 ? cur === 0 : cur > 0 && v <= cur));
      b.setAttribute("aria-pressed", cur === v ? "true" : "false");
    });
    btns.forEach(b => b.addEventListener("click", () => { const v = +b.dataset.v; if (rates[name] === v) delete rates[name]; else rates[name] = v; paint(); }));
  });
  form.addEventListener("submit", async e => {
    e.preventDefault();
    if (S.admin) { celebrate(); toast("Preview only. Nothing was sent."); return; }
    const f = new FormData(form);
    const many = k => f.getAll(k).map(Number).filter(n => n >= 1 && n <= 12);
    const one = k => (f.get(k) || "").toString();
    const txt = k => (f.get(k) || "").toString().trim().slice(0, 3000);
    // Nothing about who he is goes in here. No uid, no name, no time.
    const data = {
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
    btn.disabled = true; btn.textContent = "Laying it…"; err.textContent = "";
    try {
      const b = writeBatch(db);
      b.set(doc(gcol("feedback")), data);
      b.set(gdoc("surveyDone", S.user.uid), { done: true });
      await b.commit();
      S.surveyDone = true; celebrate();
    } catch (x) {
      btn.disabled = false; btn.textContent = "Lay my stone";
      err.textContent = /permission/.test(String(x && (x.code || x.message))) ? "Looks like your stone's already on the stack. Thank you!!" : "That didn't go through. Check your connection and try again.";
    }
  });
}

function composer(spaceId) {
  let image = null;
  const ta = richEditor({ minRows: 3, max: 5000, placeholder: "Share a reflection, a question, something that stood out…" });
  const prev = h("div", { class: "cm-imgprev" });
  const showPrev = () => { clear(prev); if (image) prev.append(h("img", { src: image, alt: "Photo to post" }), h("button", { type: "button", class: "cm-x", "aria-label": "Remove photo", onclick: () => { image = null; showPrev(); } }, "×")); };
  const msg = h("p", { class: "cm-err", role: "alert" });
  const btn = h("button", {
    class: "cm-btn", type: "button", onclick: async () => {
      const text = ta.value.trim();
      if (!text && !image) return;
      btn.disabled = true; msg.textContent = "";
      try {
        const u = image ? "" : firstUrl(text);
        const preview = u ? { url: u, site: siteOf(u), title: "", blurb: "", thumb: "", ...(await linkMeta(u)) } : null;
        const pref = await addDoc(gcol("posts"), { space: spaceId, uid: S.user.uid, text, image: image || null, createdAt: serverTimestamp(), reactions: {}, ...(preview ? { preview } : {}) });
        notify("post", { text: text || "Shared a photo", href: `#s=${encodeURIComponent(spaceId)}&p=${pref.id}`, where: spaceLabel(spaceId) });
        ta.value = ""; ta.blur(); image = null; showPrev();
      } catch (x) { msg.textContent = niceError(x); }
      btn.disabled = false;
    }
  }, "Post");
  return h("div", { class: "cm-compose" },
    h("div", { class: "cm-compose-top" }, avatar(S.user.uid, 36), ta),
    prev,
    h("div", { class: "cm-compose-bar" }, h("span", { class: "cm-bar-left" }, photoPicker(async f => {
      try { image = await compress(f, 1400); showPrev(); } catch (x) { msg.textContent = x.message; }
    }), emojiBtn(ta), fmtButtons(ta)), btn),
    msg);
}

function postNode(p) {
  const ref = gdoc("posts", p.id);
  const el = h("article", { class: "cm-post", "data-pid": p.id });
  const head = h("header", { class: "cm-post-head", "data-needs-profiles": true });
  const body = h("div", { class: "cm-post-body" });
  const reactBox = h("div");
  const toggle = h("button", { type: "button", class: "cm-talk cm-ctoggle" });
  const cwrap = h("div", { class: "cm-comments", hidden: !S.openComments.has(p.id) });
  const clist = h("div", { class: "cm-clist" });
  let cur = p, count = 0, editing = false;

  const react = reactor(ref, () => cur);
  const spaceName = () => (SPACES.find(x => x.id === cur.space) || {}).name || "";
  const sheet = () => openSheet({
    react, owner: cur.uid, text: cur.text || "",
    reply: () => { if (cwrap.hidden) toggle.click(); else cinput.focus(); },
    save: { key: "p_" + cur.id, item: { uid: cur.uid, text: (cur.text || "").slice(0, 400), href: "#s=" + encodeURIComponent(cur.space), label: spaceName() } },
    edit: () => { editing = true; paintBody(); },
    del: async () => {
      if (!confirm("Delete this post and its comments?")) return;
      try {
        const cs = await getDocs(gcol("posts", cur.id, "comments"));
        await Promise.all(cs.docs.map(d => deleteDoc(d.ref)));
        await deleteDoc(ref);
      } catch (x) { toast(niceError(x)); }
    },
    hostCanDelete: true,
    pin: { on: !!cur.pinned, toggle: () => updateDoc(ref, { pinned: !cur.pinned }).catch(x => toast(niceError(x))) },
    report: { kind: "post", where: "#s=" + encodeURIComponent(cur.space) }
  });
  const paintHead = () => {
    put(head, avatar(cur.uid, 40), h("div", {}, h("b", {}, nameOf(cur.uid)), h("small", {}, when(cur.createdAt))),
      cur.pinned ? h("span", { class: "cm-pin-tag" }, "Pinned") : null,
      h("button", { type: "button", class: "cm-more", "aria-label": "Post options", onclick: sheet }, "•••"));
  };
  longPress(el, sheet);
  head.addEventListener("profiles", paintHead);
  const paintBody = () => {
    clear(body);
    if (editing) {
      const ta = richEditor({ minRows: 3, max: 5000 }); ta.value = cur.text || "";
      body.append(h("div", { class: "cm-tb-bar" }, fmtButtons(ta)), ta, h("div", { class: "cm-row" },
        h("button", { class: "cm-btn sm", onclick: async () => { try { await updateDoc(ref, { text: ta.value.trim(), editedAt: serverTimestamp() }); editing = false; } catch (x) { toast(niceError(x)); } } }, "Save"),
        h("button", { class: "cm-ghost", onclick: () => { editing = false; paintBody(); } }, "Cancel")));
      return;
    }
    if (cur.text) body.append(h("p", { class: "cm-text" }, richText(cur.text)));
    if (cur.preview && httpsOnly(cur.preview.url)) body.append(linkCard(cur.preview));
    if (cur.image && /^data:image\//.test(cur.image)) body.append(h("img", { class: "cm-img", src: cur.image, alt: "Photo shared by " + nameOf(cur.uid), loading: "lazy" }));
    if (cur.editedAt) body.append(editedLine(cur.editedAt));
  };
  const paintReact = () => { put(reactBox, reactionBar(cur, react, sheet)); };
  const paintToggle = () => paintTalk(toggle, count, !cwrap.hidden);
  toggle.addEventListener("click", () => { cwrap.hidden = !cwrap.hidden; cwrap.hidden ? S.openComments.delete(cur.id) : S.openComments.add(cur.id); paintToggle(); if (!cwrap.hidden) cinput.focus(); });

  const cinput = richEditor({ minRows: 1, max: 3000, placeholder: "Write a comment…" });
  const csend = h("button", {
    class: "cm-btn sm", type: "button", onclick: async () => {
      const t = cinput.value.trim(); if (!t) return;
      csend.disabled = true;
      try {
        const cref = await addDoc(gcol("posts", cur.id, "comments"), { uid: S.user.uid, text: t, createdAt: serverTimestamp(), reactions: {} }); cinput.value = ""; cinput.blur();
        notify("comment", { text: t, href: `#s=${encodeURIComponent(cur.space)}&p=${cur.id}&c=${cref.id}`, where: spaceLabel(cur.space) });
      }
      catch (x) { toast(niceError(x)); }
      csend.disabled = false;
    }
  }, "Send");
  cwrap.append(clist, h("div", { class: "cm-cbox rich" }, avatar(S.user.uid, 30), h("div", { class: "cm-cbox-main" }, cinput, h("div", { class: "cm-cbox-tools" }, fmtButtons(cinput), emojiBtn(cinput), csend))));

  const cmap = new Map();
  const unsub = onSnapshot(query(gcol("posts", p.id, "comments"), orderBy("createdAt")), snap => {
    count = snap.size; paintToggle();
    const seen = new Set();
    snap.docs.forEach((d, i) => {
      seen.add(d.id);
      const c = { id: d.id, ...d.data() };
      let n = cmap.get(d.id);
      if (!n) { n = commentNode(p.id, c, () => cur.space, () => cinput.focus()); cmap.set(d.id, n); } else n.update(c);
      if (clist.children[i] !== n.el) clist.insertBefore(n.el, clist.children[i] || null);
    });
    for (const [cid, n] of cmap) if (!seen.has(cid)) { n.el.remove(); cmap.delete(cid); }
  });

  el.append(head, body, h("div", { class: "cm-social" }, reactBox, toggle), cwrap);
  paintHead(); paintBody(); paintReact(); paintToggle();
  return { el, stop: unsub, update(np) { cur = np; paintHead(); if (!editing) paintBody(); paintReact(); } };
}

function commentNode(postId, c, spaceOf, focusReply, col) {
  const ref = gdoc(...(col || ["posts", postId, "comments"]), c.id);
  const el = h("div", { class: "cm-comment", "data-cid": c.id, "data-needs-profiles": true });
  let cur = c, editing = false;
  const react = reactor(ref, () => cur);
  const sheet = () => openSheet({
    react, owner: cur.uid, text: cur.text || "",
    reply: focusReply,
    save: { key: "c_" + postId + "_" + cur.id, item: { uid: cur.uid, text: (cur.text || "").slice(0, 400), href: "#s=" + encodeURIComponent(spaceOf()), label: "comment" } },
    edit: () => { editing = true; paint(); },
    del: async () => { if (confirm("Delete this comment?")) { try { await deleteDoc(ref); } catch (x) { toast(niceError(x)); } } },
    hostCanDelete: true,
    report: { kind: col ? "toolbox" : "comment", where: "#s=" + encodeURIComponent(spaceOf()) }
  });
  const paint = () => {
    clear(el);
    const bubble = h("div", { class: "cm-cbub" },
      h("div", { class: "cm-cmeta" }, h("b", {}, nameOf(cur.uid)), h("small", {}, when(cur.createdAt))));
    if (editing) {
      const ta = richEditor({ minRows: 2, max: 3000 }); ta.value = cur.text || "";
      bubble.append(h("div", { class: "cm-tb-bar" }, fmtButtons(ta)));
      bubble.append(ta, h("div", { class: "cm-row" },
        h("button", { class: "cm-btn sm", onclick: async () => { try { await updateDoc(ref, { text: ta.value.trim(), editedAt: serverTimestamp() }); editing = false; paint(); } catch (x) { toast(niceError(x)); } } }, "Save"),
        h("button", { class: "cm-ghost", onclick: () => { editing = false; paint(); } }, "Cancel")));
    } else { bubble.append(h("p", { class: "cm-text" }, richText(cur.text || ""))); if (cur.editedAt) bubble.append(editedLine(cur.editedAt)); }
    if (!editing) longPress(bubble, sheet);
    const tools = h("div", { class: "cm-ctools" }, reactionBar(cur, react, sheet),
      h("button", { type: "button", class: "cm-more sm", "aria-label": "Comment options", onclick: sheet }, "•••"));
    el.append(avatar(cur.uid, 30), h("div", { class: "cm-cwrap" }, bubble, tools));
  };
  el.addEventListener("profiles", paint);
  paint();
  return { el, update(nc) { cur = nc; if (!editing) paint(); } };
}


// ---------------------------------------------------------------- WEDNESDAY (the live room)
// The room lives on Daily. Jason saves the room link, the day and time, and his Daily key in Host.
// His browser signs a pass for each man (only that man can read his), and one with host controls for him.
const TZS = [["America/New_York", "ET"], ["America/Chicago", "CT"], ["America/Denver", "MT"], ["America/Los_Angeles", "PT"]];
const DAYS = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"];
const tzParts = (d, tz) => Object.fromEntries(new Intl.DateTimeFormat("en-US", { timeZone: tz, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", second: "2-digit", weekday: "short" }).formatToParts(d).map(p => [p.type, p.value]));
const tzOffset = (d, tz) => { const p = tzParts(d, tz); return Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour % 24, +p.minute, +p.second) - Math.floor(d.getTime() / 1000) * 1000; };
const zoned = (y, m, d, hh, mm, tz) => { const g = Date.UTC(y, m - 1, d, hh, mm); let t = g - tzOffset(new Date(g), tz); t = g - tzOffset(new Date(t), tz); return new Date(t); };
// The next gathering (or the one happening now): its start, its end, and a key for its RSVPs
function nextSession(c) {
  if (!c || !c.time) return null;
  const tz = c.tz || "America/New_York", [hh, mm] = c.time.split(":").map(Number), len = (c.minutes || 90) * 60e3;
  const now = Date.now();
  for (let k = 0; k < 9; k++) {
    const p = tzParts(new Date(now + k * 864e5), tz);
    const start = zoned(+p.year, +p.month, +p.day, hh, mm, tz);
    if (p.weekday !== DAYS[c.day ?? 3].slice(0, 3)) continue;
    const end = new Date(start.getTime() + len);
    if (end.getTime() + 30 * 60e3 < now) continue;
    return { start, end, key: `${p.year}-${p.month}-${p.day}`, open: now >= start.getTime() - 15 * 60e3 && now <= end.getTime() + 30 * 60e3, live: now >= start.getTime() && now <= end.getTime() };
  }
  return null;
}
const tzShort = tz => (TZS.find(t => t[0] === tz) || [0, ""])[1];
const sessionWhen = (sess, tz) => sess.start.toLocaleDateString("en-US", { timeZone: tz, weekday: "short", month: "short", day: "numeric" }) + " · " + sess.start.toLocaleTimeString("en-US", { timeZone: tz, hour: "numeric", minute: "2-digit" }) + " " + tzShort(tz);
const untilText = ms => { const m = Math.round(ms / 60e3); if (m < 60) return `in ${m} min`; const hr = Math.round(m / 60); if (hr < 36) return `in ${hr} hour${hr === 1 ? "" : "s"}`; const d = Math.round(hr / 24); return `in ${d} days`; };

function liveCard(onlyOpen) {
  const box = h("section", { class: "cm-live", "data-needs-profiles": true, hidden: true });
  let cfg = null, rs = {}, sess = null, stopRs = null, tick = null;
  const paint = () => {
    if ((!cfg || !cfg.url) && onlyOpen) { box.hidden = true; return; }
    if (!cfg || !cfg.url) { box.hidden = !S.admin; if (S.admin) put(box, h("div", { class: "cm-live-in" }, h("p", { class: "eyebrow" }, "Wednesday gatherings"), h("h2", {}, "Set up your ", h("em", {}, "room")), h("p", { class: "cm-live-sub" }, "Only you see this. Add the room in Host and the men get a card here with RSVP and a Join button."), h("a", { class: "cm-btn sm", href: "#host" }, "Open Host"))); return; }
    box.hidden = false;
    sess = nextSession(cfg);
    if (!sess || (onlyOpen && !sess.open)) { put(box); box.hidden = true; return; }
    const tz = cfg.tz || "America/New_York";
    const men = rs.men || {}, mine = men[S.user.uid] || "";
    const going = Object.keys(men).filter(u => men[u] === "in");
    const status = sess.live ? "Live now" : sess.open ? "The room's open" : untilText(sess.start.getTime() - Date.now());
    const canJoin = sess.open || S.admin;
    const pick = async v => {
      const ref = gdoc("rsvp", sess.key);
      try { if (rs.men) await updateDoc(ref, { ["men." + S.user.uid]: mine === v ? deleteField() : v }); else await setDoc(ref, { men: { [S.user.uid]: v } }); }
      catch (x) { try { await setDoc(ref, { men: { [S.user.uid]: v } }, { merge: true }); } catch (y) { toast(niceError(y)); } }
    };
    const wk = SPACES.find(x => x.week === weekNow());
    put(box, h("div", { class: "cm-live-in" + (sess.live ? " is-live" : "") },
      h("div", { class: "cm-live-top" },
        h("div", {}, h("p", { class: "eyebrow" }, sess.live ? h("span", { class: "cm-live-dot" }) : null, `${DAYS[cfg.day ?? 3]} gathering`),
          h("h2", {}, sessionWhen(sess, tz)),
          h("p", { class: "cm-live-sub" }, wk ? `Week ${String(wk.week).padStart(2, "0")} · ${wk.short || wk.name}` : "", wk ? h("span", {}, " · ") : null, h("b", {}, status))),
        h("button", { type: "button", class: "cm-btn cm-live-join", disabled: !canJoin, onclick: () => go("#live") }, canJoin ? "Join" : "Opens 15 min before")),
      h("div", { class: "cm-live-rsvp" },
        h("button", { type: "button", class: "cm-rsvp" + (mine === "in" ? " on" : ""), "aria-pressed": mine === "in" ? "true" : "false", onclick: () => pick("in") }, mine === "in" ? "✓ I'm in" : "I'm in"),
        h("button", { type: "button", class: "cm-rsvp out" + (mine === "out" ? " on" : ""), "aria-pressed": mine === "out" ? "true" : "false", onclick: () => pick("out") }, "Can't make it"),
        h("span", { class: "cm-live-who" }, going.slice(0, 8).map(u => avatar(u, 26)), going.length ? h("small", {}, `${going.length} coming`) : h("small", {}, "Be the first to say you're in"))),
      cfg.record ? h("p", { class: "cm-live-note" }, "Sessions are recorded for the group's recap.") : null));
  };
  box.addEventListener("profiles", paint);
  S.viewUnsubs.push(onSnapshot(gdoc("live", "config"), d => {
    cfg = d.exists() ? d.data() : null;
    const s2 = nextSession(cfg);
    if (stopRs) { stopRs(); stopRs = null; }
    if (s2) stopRs = onSnapshot(gdoc("rsvp", s2.key), r => { rs = r.exists() ? r.data() : {}; paint(); }, () => {});
    paint();
  }, () => {}));
  tick = setInterval(paint, 60e3);
  S.viewUnsubs.push(() => { clearInterval(tick); if (stopRs) stopRs(); });
  return box;
}

let dailyLib = null;
const loadDaily = () => dailyLib || (dailyLib = new Promise((ok, no) => {
  if (window.DailyIframe) return ok(window.DailyIframe);
  const sc = document.createElement("script"); sc.src = "https://unpkg.com/@daily-co/daily-js"; sc.crossOrigin = "anonymous";
  sc.onload = () => ok(window.DailyIframe); sc.onerror = () => { dailyLib = null; no(new Error("The video room didn't load. Check your connection and try again.")); };
  document.head.append(sc);
}));
// One place, every week: RSVP, then Join when the room opens
function renderGathering() {
  const chips = spaceChips("gathering");
  shell("spaces", h("div", { class: "cm-main" }, chips,
    h("header", { class: "cm-space-head" },
      h("p", { class: "eyebrow" }, "Same place every week"), h("h1", {}, "The ", h("em", {}, "gathering")),
      h("p", { class: "cm-lead" }, "Say if you're in, then tap Join when the room opens, 15 minutes before we start.")),
    liveCard()));
  setTimeout(() => { const on = chips.querySelector(".on"); if (on) on.scrollIntoView({ inline: "center", block: "nearest" }); }, 0);
}
// Cairn's own room, on Daily's video engine. We draw every tile ourselves, so the man talking
// gets a green outline, blur sits in the camera menu, and the host has mute-all and breakouts.
// Line icons for the room, drawn in the site's own stroke style
const RI = {
  mic: '<rect x="9" y="3" width="6" height="11" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
  micOff: '<rect x="9" y="3" width="6" height="11" rx="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M8.5 21h7M4 4l16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
  cam: '<rect x="3" y="6.5" width="12.5" height="11" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M15.5 10.5 21 7.5v9l-5.5-3" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
  camOff: '<rect x="3" y="6.5" width="12.5" height="11" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M15.5 10.5 21 7.5v9l-5.5-3M3 4l17 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
  share: '<rect x="3" y="4.5" width="18" height="12" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12 13.5V8m0 0-2.5 2.5M12 8l2.5 2.5M8 20h8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>',
  hand: '<path d="M8 12V5.5a1.5 1.5 0 0 1 3 0V11m0-6.5V4a1.5 1.5 0 0 1 3 0v7m0-5.5a1.5 1.5 0 0 1 3 0V13c0 4-2.5 7-6.5 7-3 0-4.6-1.7-6-4.3L3.3 12.8a1.5 1.5 0 0 1 2.4-1.7L8 13.5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
  smile: '<circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M8.5 14a4.5 4.5 0 0 0 7 0" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="9.3" cy="10" r="1" fill="currentColor"/><circle cx="14.7" cy="10" r="1" fill="currentColor"/>',
  chat: '<path d="M4 5.5h16v10H10l-4.5 3.5v-3.5H4z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/>',
  people: '<circle cx="9" cy="8.5" r="3.2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M3 19.5c.6-3.3 3-5 6-5s5.4 1.7 6 5M15.5 5.6a3.2 3.2 0 0 1 0 6M17.5 14.8c1.8.6 3 2.2 3.5 4.7" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
  muteAll: '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M16 9.5l5 5m0-5-5 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
  rooms: '<rect x="3.5" y="4.5" width="7" height="6" rx="1" fill="none" stroke="currentColor" stroke-width="1.7"/><rect x="13.5" y="4.5" width="7" height="6" rx="1" fill="none" stroke="currentColor" stroke-width="1.7"/><rect x="3.5" y="13.5" width="7" height="6" rx="1" fill="none" stroke="currentColor" stroke-width="1.7"/><rect x="13.5" y="13.5" width="7" height="6" rx="1" fill="none" stroke="currentColor" stroke-width="1.7"/>',
  blur: '<circle cx="12" cy="9" r="3.2" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M6 19.5c.7-3 3.1-4.6 6-4.6s5.3 1.6 6 4.6" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M3 5h.01M3 9h.01M3 13h.01M21 5h.01M21 9h.01M21 13h.01M5.5 3h.01M18.5 3h.01" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>',
  gear: '<circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12 2.5v2.2M12 19.3v2.2M4.6 4.6l1.6 1.6M17.8 17.8l1.6 1.6M2.5 12h2.2M19.3 12h2.2M4.6 19.4l1.6-1.6M17.8 6.2l1.6-1.6" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><circle cx="12" cy="12" r="6.3" fill="none" stroke="currentColor" stroke-width="1.7"/>',
  speaker: '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/>',
  rec: '<circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="12" cy="12" r="4" fill="currentColor"/>'
};
const ROOM_EMOJI = ["👍", "❤️", "🙏", "🔥", "👏", "😂"];
const isPhone = () => /iPhone|iPad|Android/.test(navigator.userAgent);
async function renderLive() {
  const stage = h("div", { class: "cm-room" }, h("p", { class: "cm-empty" }, "Opening the room…"));
  shell("spaces", h("div", { class: "cm-main cm-live-page" },
    h("div", { class: "cm-live-bar" }, h("a", { class: "cm-small-link", href: "#s=gathering" }, "← Back"), h("p", { class: "eyebrow" }, h("span", { class: "cm-live-dot" }), "The gathering")),
    stage));
  document.body.classList.add("cm-in-live");
  S.viewUnsubs.push(() => document.body.classList.remove("cm-in-live"));
  let co = null;
  S.viewUnsubs.push(() => { if (co) { try { co.leave(); co.destroy(); } catch (e) {} co = null; } });
  try {
    const [c, pass] = await Promise.all([getDoc(gdoc("live", "config")), getDoc(gdoc("passes", S.user.uid))]);
    const cfg = c.exists() ? c.data() : null;
    if (!cfg || !cfg.url) throw new Error("The room isn't set up yet.");
    if (!pass.exists() || !pass.data().token) throw new Error("Your pass to the room isn't ready yet. Let Jason know and he'll sort it.");
    const sess = nextSession(cfg);
    if (!S.admin && !(sess && sess.open)) throw new Error("The room opens 15 minutes before the gathering.");
    const Daily = await loadDaily();
    co = Daily.createCallObject({ subscribeToTracksAutomatically: true });
    S.liveCo = co;
    await runRoom(stage, Daily, co, cfg, pass.data().token);
  } catch (x) {
    put(stage, h("div", { class: "cm-note" }, h("p", {}, x.message || niceError(x)), h("a", { class: "cm-btn sm", href: "#s=gathering" }, "Back")));
  }
}

// Tap a photo to see it big; tap anywhere or press Esc to close
function viewPhoto(src) {
  const close = () => { box.remove(); document.removeEventListener("keydown", key); };
  const key = e => { if (e.key === "Escape") close(); };
  const box = h("div", { class: "cm-viewer", role: "dialog", "aria-label": "Photo", onclick: close }, h("img", { src, alt: "" }), h("button", { type: "button", class: "cm-x", "aria-label": "Close" }, "×"));
  document.body.append(box); document.addEventListener("keydown", key);
}
async function runRoom(stage, Daily, co, cfg, myPass) {
  const me = (S.profile && S.profile.name) || nameOf(S.user.uid);
  const sup = (Daily.supportedBrowser && Daily.supportedBrowser()) || {};
  const canBlur = !isPhone();
  const blurHint = sup.supportsVideoProcessing === false ? " (this browser reports it can't run video effects; in Chrome, turn on Settings › System › Use graphics acceleration)" : "";
  const canShare = !isPhone();
  const st = { where: "main", url: cfg.url, token: myPass, label: "", view: "grid", blur: false, hands: new Set(), talking: new Map(), chat: [], unread: 0, panel: "", rec: false, endsAt: 0, focus: "" };
  // Background: none, blur, or the Cairn backdrop (hides the room completely). Remembered for next week.
  st.bg = "none"; st.blur = false; // blur starts off each time; he turns it on if he wants it
  const tiles = new Map();
  const grid = h("div", { class: "cm-grid" });
  const screenBox = h("div", { class: "cm-screen", hidden: true });
  const banner = h("div", { class: "cm-room-banner", hidden: true });
  const topLeft = h("span", { class: "cm-room-where" });
  const recDot = h("span", { class: "cm-rec", hidden: true }, h("i"), "Recording");
  const bar = h("div", { class: "cm-controls" });
  const side = h("aside", { class: "cm-side", hidden: true });
  const area = h("div", { class: "cm-area" }, screenBox, grid);
  const shellEl = h("div", { class: "cm-room-in" },
    h("div", { class: "cm-room-top" }, topLeft, recDot, h("span", { class: "cm-room-views" },
      h("button", { type: "button", class: "cm-vbtn", "data-v": "speaker", "data-tip": "Speaker view", "aria-label": "Speaker view", onclick: () => { st.view = "speaker"; layout(); } }, svgIcon('<rect x="3" y="5" width="18" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/><rect x="14" y="8" width="5" height="4" fill="currentColor"/><rect x="14" y="13" width="5" height="4" fill="none" stroke="currentColor" stroke-width="1.2"/>')),
      h("button", { type: "button", class: "cm-vbtn", "data-v": "grid", "data-tip": "Grid view", "aria-label": "Grid view", onclick: () => { st.view = "grid"; layout(); } }, svgIcon('<rect x="3" y="5" width="18" height="14" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M3 12h18M9 5v14M15 5v14" stroke="currentColor" stroke-width="1.4"/>')))),
    banner, h("div", { class: "cm-room-body" }, area, side), bar);

  // ---------- tiles
  const tileFor = p => {
    let t = tiles.get(p.session_id);
    if (!t) {
      const video = h("video", { autoplay: true, playsinline: true }); video.muted = true;
      const audio = p.local ? null : h("audio", { autoplay: true });
      const name = h("span", { class: "cm-tname" });
      const mic = h("span", { class: "cm-tmic" });
      const hand = h("span", { class: "cm-thand", hidden: true }, svgIcon(RI.hand));
      const host = S.admin && !p.local ? h("button", { type: "button", class: "cm-tmore", "aria-label": "Options", onclick: e => { e.stopPropagation(); tileMenu(p.session_id, t.el); } }, "•••") : null;
      const av = h("span", { class: "cm-tav" });
      const el = h("div", { class: "cm-tile" + (p.local ? " me" : ""), onclick: () => { st.focus = p.session_id; if (st.view === "speaker") layout(); } }, av, video, audio, h("div", { class: "cm-tfoot" }, mic, name), hand, host);
      t = { el, video, audio, name, mic, hand, av, vtrack: null, atrack: null };
      tiles.set(p.session_id, t);
    }
    return t;
  };
  const playable = tr => tr && (tr.state === "playable" || tr.state === "sendable") && tr.persistentTrack;
  const paintTile = p => {
    const t = tileFor(p);
    const uid = p.user_id || "";
    const nm = p.local ? me + " (you)" : (p.user_name || nameOf(uid));
    t.name.textContent = nm;
    const v = p.tracks && p.tracks.video, a = p.tracks && p.tracks.audio;
    const vt = playable(v) ? v.persistentTrack : null;
    if (vt !== t.vtrack) { t.vtrack = vt; t.video.srcObject = vt ? new MediaStream([vt]) : null; }
    t.el.classList.toggle("novid", !vt);
    if (!vt) put(t.av, (S.profiles[uid] && S.profiles[uid].photo) ? avatar(uid, 72) : h("b", {}, (nm || "?").charAt(0).toUpperCase()));
    if (t.audio) { const at = playable(a) ? a.persistentTrack : null; if (at !== t.atrack) { t.atrack = at; t.audio.srcObject = at ? new MediaStream([at]) : null; if (st.cur && st.cur.audiooutput && t.audio.setSinkId) t.audio.setSinkId(st.cur.audiooutput).catch(() => {}); } }
    const muted = !(a && (a.state === "playable" || a.state === "sendable")) || (p.local && !p.audio);
    if (t.mic.dataset.m !== String(muted)) { t.mic.dataset.m = String(muted); put(t.mic, muted ? svgIcon(RI.micOff) : null); } t.el.classList.toggle("muted", muted);
    t.hand.hidden = !st.hands.has(p.session_id);
    t.el.classList.toggle("owner", !!p.owner);
  };
  const paintAll = () => {
    const ps = co.participants() || {};
    const live = new Set(Object.values(ps).map(p => p.session_id));
    for (const [id, t] of tiles) if (!live.has(id)) { t.el.remove(); tiles.delete(id); }
    Object.values(ps).forEach(paintTile);
    // A shared screen takes the big spot
    const sharer = Object.values(ps).find(p => playable(p.tracks && p.tracks.screenVideo));
    if (sharer) {
      const tr = sharer.tracks.screenVideo.persistentTrack;
      let v = screenBox.querySelector("video");
      if (!v) { v = h("video", { autoplay: true, playsinline: true }); v.muted = true; screenBox.append(v, h("span", { class: "cm-tname" })); }
      if (!v.srcObject || v.srcObject.getVideoTracks()[0] !== tr) v.srcObject = new MediaStream([tr]);
      screenBox.querySelector(".cm-tname").textContent = (sharer.local ? "You are" : (sharer.user_name || "Someone") + " is") + " sharing";
      screenBox.hidden = false;
    } else { screenBox.hidden = true; clear(screenBox); }
    layout(); paintBar();
  };
  const layout = () => {
    const ids = [...tiles.keys()];
    const n = ids.length;
    shellEl.classList.toggle("speaker", st.view === "speaker" && n > 1);
    shellEl.classList.toggle("sharing", !screenBox.hidden);
    shellEl.querySelectorAll(".cm-vbtn").forEach(b => b.classList.toggle("on", b.dataset.v === st.view));
    const big = st.view === "speaker" ? (tiles.has(st.focus) ? st.focus : ids.find(id => st.talking.has(id)) || st.lastSpeaker || ids.find(id => !tiles.get(id).el.classList.contains("me")) || ids[0]) : null;
    ids.forEach(id => { const t = tiles.get(id); t.el.classList.toggle("big", id === big); if (t.el.parentNode !== grid) grid.append(t.el); });
    const cols = n <= 1 ? 1 : n <= 4 ? 2 : n <= 9 ? 3 : 4;
    grid.style.setProperty("--cols", innerWidth < 600 ? Math.min(cols, 2) : cols);
  };
  addEventListener("resize", layout); S.viewUnsubs.push(() => removeEventListener("resize", layout));

  // ---------- who's talking: green outline while the voice is up
  const setTalk = (id, on) => {
    const t = tiles.get(id); if (!t) return;
    if (on) { clearTimeout(st.talking.get(id)); st.talking.set(id, setTimeout(() => { st.talking.delete(id); t.el.classList.remove("talking"); if (st.view === "speaker") layout(); }, 700)); if (!t.el.classList.contains("talking")) { t.el.classList.add("talking"); st.lastSpeaker = id; if (st.view === "speaker") layout(); } }
  };
  co.on("active-speaker-change", e => { const id = e && e.activeSpeaker && e.activeSpeaker.peerId; if (id) setTalk(id, true); });
  co.on("remote-participants-audio-level", e => { Object.entries((e && e.participantsAudioLevel) || {}).forEach(([id, lv]) => { if (lv > 0.04) setTalk(id, true); }); });
  co.on("local-audio-level", e => { const p = co.participants().local; if (e && e.audioLevel > 0.04 && p && p.audio) setTalk(p.session_id, true); });

  // ---------- messages between us: hands, reactions, chat, breakout passes
  const send = (data, to) => { try { co.sendAppMessage(data, to || "*"); } catch (e) {} };
  const floatEmoji = (id, e) => {
    const t = tiles.get(id); const host = t ? t.el : grid;
    const f = h("span", { class: "cm-float" }, e); host.append(f); setTimeout(() => f.remove(), 2600);
  };
  co.on("app-message", ev => {
    const d = ev && ev.data || {}, from = ev && ev.fromId;
    if (d.t === "hand") { d.on ? st.hands.add(from) : st.hands.delete(from); paintAll(); if (d.on && S.admin) toast(`${d.name || "Someone"} raised his hand`); }
    if (d.t === "react") floatEmoji(from, d.e);
    if (d.t === "chat") {
      const m = { id: String(d.id || Math.random()), name: d.name, text: String(d.text || "").slice(0, 1000), at: Date.now(), from, re: d.re || null, rx: {}, img: null };
      st.chat.push(m); if (st.panel !== "chat") st.unread++; paintSide(); paintBar();
      if (d.img && /^[A-Za-z0-9_-]{6,40}$/.test(d.img)) getDoc(gdoc("livechat", d.img)).then(x => { if (x.exists() && /^data:image\//.test(x.data().image || "")) { m.img = x.data().image; if (st.panel === "chat") paintSide(); } }).catch(() => {});
    }
    if (d.t === "chat-edit") { const m = st.chat.find(x => x.id === d.id && x.from === from); if (m) { m.text = String(d.text || "").slice(0, 1000); m.edited = true; if (st.panel === "chat") paintSide(); } }
    if (d.t === "chat-react") { const m = st.chat.find(x => x.id === d.id); if (m) { const who = (m.rx[d.e] = m.rx[d.e] || []); const i = who.indexOf(d.name); d.on ? (i < 0 && who.push(d.name)) : (i >= 0 && who.splice(i, 1)); if (!who.length) delete m.rx[d.e]; if (st.panel === "chat") paintSide(); } }
    if (d.t === "bk" && d.url && d.token) moveTo(d.url, d.token, d.label, d.endsAt);
    if (d.t === "bk-home") goHome();
  });

  // ---------- breakouts: Jason signs a pass for each man to his small room and sends it only to him
  const bkRef = gdoc("live", "breakout");
  S.viewUnsubs.push(onSnapshot(bkRef, d => {
    const b = d.exists() ? d.data() : {};
    if (st.where !== "main" && !b.on) goHome();
    st.endsAt = b.on ? (b.endsAt || 0) : 0;
    paintBanner();
  }, () => {}));
  const paintBanner = () => {
    const left = st.endsAt ? Math.max(0, Math.round((st.endsAt - Date.now()) / 1000)) : 0;
    if (st.where !== "main") { banner.hidden = false; put(banner, h("b", {}, st.label), left ? ` · back to the main room in ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")}` : "", h("button", { type: "button", class: "cm-link", onclick: goHome }, "Back to main room")); if (st.endsAt && left === 0) goHome(); }
    else if (S.admin && st.endsAt) { banner.hidden = false; put(banner, h("b", {}, "Breakouts are on"), ` · ${Math.floor(left / 60)}:${String(left % 60).padStart(2, "0")} left`, h("button", { type: "button", class: "cm-link", onclick: endBreakouts }, "Bring everyone back")); if (left === 0) endBreakouts(); }
    else banner.hidden = true;
    topLeft.textContent = st.where === "main" ? "Main room" : st.label;
  };
  const tick = setInterval(paintBanner, 1000); S.viewUnsubs.push(() => clearInterval(tick));
  let moving = false;
  async function moveTo(url, token, label, endsAt) {
    if (moving) return; moving = true;
    try { await co.leave(); } catch (e) {}
    tiles.forEach(t => t.el.remove()); tiles.clear(); st.hands.clear(); st.chat = [];
    st.where = url === cfg.url ? "main" : "breakout"; st.url = url; st.token = token; st.label = label || ""; if (endsAt) st.endsAt = endsAt;
    await joinNow(); moving = false; paintBanner();
  }
  function goHome() { if (st.where === "main") return; moveTo(cfg.url, myPass, "Main room"); }
  async function startBreakouts(rooms, minutes) {
    const sec = (await getDoc(doc(db, "hostkeys", "daily"))).data() || {};
    if (!sec.key || !sec.domain) throw new Error("Save your Daily key in Host first.");
    const base = roomOf(cfg.url), endsAt = Date.now() + minutes * 60e3;
    const now = Math.floor(Date.now() / 1000);
    for (let i = 0; i < rooms.length; i++) {
      const name = `${base}-b${i + 1}`;
      try {
        await fetch("https://api.daily.co/v1/rooms", { method: "POST", headers: { Authorization: "Bearer " + sec.key, "Content-Type": "application/json" },
          body: JSON.stringify({ name, privacy: "private", properties: { max_participants: 20, start_audio_off: true } }) });
      } catch (e) { /* already there is fine */ }
    }
    await setDoc(bkRef, { on: true, endsAt, rooms: rooms.length, updatedAt: serverTimestamp() });
    const domainUrl = cfg.url.replace(/\/[^/]+$/, "");
    for (let i = 0; i < rooms.length; i++) for (const p of rooms[i]) {
      const token = await signPass(sec.key, { r: `${base}-b${i + 1}`, d: sec.domain, iat: now, exp: now + minutes * 60 + 3600, u: p.user_name || "Member", ud: p.user_id || "", o: false, eje: minutes * 60 + 120 });
      send({ t: "bk", url: `${domainUrl}/${base}-b${i + 1}`, token, label: `Room ${i + 1}`, endsAt }, p.session_id);
    }
    st.bkRooms = rooms.length; st.bkSec = sec; toast(`${rooms.length} breakout rooms open for ${minutes} min ✓`);
  }
  async function endBreakouts() { try { await setDoc(bkRef, { on: false, endsAt: 0, rooms: 0, updatedAt: serverTimestamp() }); } catch (x) { toast(niceError(x)); } }
  async function visitRoom(i) {
    const sec = st.bkSec || (await getDoc(doc(db, "hostkeys", "daily"))).data() || {};
    const base = roomOf(cfg.url), now = Math.floor(Date.now() / 1000);
    const token = await signPass(sec.key, { r: `${base}-b${i}`, d: sec.domain, iat: now, exp: now + 7200, u: me, ud: S.user.uid, o: true, eje: 7200 });
    moveTo(cfg.url.replace(/\/[^/]+$/, "") + `/${base}-b${i}`, token, `Room ${i}`);
  }

  // ---------- the side panel: chat, people (and host tools), breakouts
  const paintSide = () => {
    side.hidden = !st.panel;
    shellEl.classList.toggle("has-side", !!st.panel);
    if (!st.panel) return;
    const head = (t) => h("div", { class: "cm-side-head" }, h("b", {}, t), h("button", { type: "button", class: "cm-x", "aria-label": "Close", onclick: () => { st.panel = ""; paintSide(); paintBar(); } }, "×"));
    if (st.panel === "chat") {
      st.unread = 0;
      const inp = h("input", { type: "text", placeholder: st.replyTo ? `Reply to ${st.replyTo.name}` : "Say something to the room", maxlength: 1000, value: st.draft || "" });
      inp.addEventListener("input", () => { st.draft = inp.value; });
      const go = async () => {
        const t = inp.value.trim(), photo = st.photo; if (!t && !photo) return;
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
        const re = st.replyTo ? { id: st.replyTo.id, name: st.replyTo.name, text: st.replyTo.text.slice(0, 120) } : null;
        let img = null;
        if (photo) {
          try { const ref = await addDoc(gcol("livechat"), { uid: S.user.uid, image: photo, at: serverTimestamp() }); img = ref.id; }
          catch (x) { toast(niceError(x)); return; }
        }
        send({ t: "chat", id, name: me, text: t, re, img }); st.chat.push({ id, name: me, text: t, at: Date.now(), mine: true, re, rx: {}, img: photo || null });
        st.draft = ""; st.replyTo = null; st.photo = null; paintSide();
      };
      const pick = h("input", { type: "file", accept: "image/*", hidden: true, onchange: async e => {
        const f = e.target.files && e.target.files[0]; e.target.value = ""; if (!f) return;
        try { st.photo = await compress(f, 1280, 450000); paintSide(); } catch (x) { toast(x.message); }
      } });
      inp.addEventListener("keydown", e => { if (e.key === "Enter") go(); if (e.key === "Escape" && st.replyTo) { st.replyTo = null; paintSide(); } });
      const react = (m, e) => { const who = (m.rx[e] = m.rx[e] || []); const on = !who.includes(me); on ? who.push(me) : who.splice(who.indexOf(me), 1); if (!who.length) delete m.rx[e]; send({ t: "chat-react", id: m.id, e, on, name: me }); st.pick = ""; paintSide(); };
      // One message: the bubble holds who and what; underneath, reactions on the left and Reply / Edit on the right,
      // the same way comments sit across the rest of the site
      const msgEl = m => {
        const editing = st.editing === m.id;
        let body;
        if (editing) {
          const ed = h("input", { type: "text", class: "cm-cmsg-edit", value: m.text, maxlength: 1000 });
          const save = () => { const t = ed.value.trim(); if (!t) return; if (t !== m.text) { m.text = t; m.edited = true; send({ t: "chat-edit", id: m.id, text: t }); } st.editing = ""; paintSide(); };
          ed.addEventListener("keydown", e => { if (e.key === "Enter") save(); if (e.key === "Escape") { st.editing = ""; paintSide(); } });
          setTimeout(() => { ed.focus(); ed.setSelectionRange(ed.value.length, ed.value.length); }, 0);
          body = h("div", { class: "cm-cmsg-editbox" }, ed, h("div", { class: "cm-row" }, h("button", { type: "button", class: "cm-link", onclick: () => { st.editing = ""; paintSide(); } }, "Cancel"), h("button", { type: "button", class: "cm-btn sm", onclick: save }, "Save")));
        } else body = [
          m.img ? h("button", { type: "button", class: "cm-cmsg-photo", "aria-label": "Open photo", onclick: () => viewPhoto(m.img) }, h("img", { src: m.img, alt: "Photo from " + (m.mine ? "you" : m.name) })) : null,
          m.text ? h("p", {}, linkify(m.text)) : null];
        const rx = Object.entries(m.rx || {});
        return h("div", { class: "cm-cmsg-wrap" + (m.mine ? " mine" : "") },
          h("div", { class: "cm-cmsg" + (m.mine ? " mine" : "") },
            h("b", { class: "cm-cmsg-who" }, m.mine ? "You" : m.name),
            m.re ? h("div", { class: "cm-cmsg-re" }, h("b", {}, m.re.name), " ", m.re.text) : null,
            body),
          editing ? null : h("div", { class: "cm-cmsg-foot" },
            h("div", { class: "cm-cmsg-rx" },
              h("button", { type: "button", class: "cm-cmsg-add", "aria-label": "React", "data-tip": "React", onclick: () => { st.pick = st.pick === m.id ? "" : m.id; paintSide(); } }, svgIcon(RI.smile)),
              rx.map(([e, who]) => h("button", { type: "button", class: "cm-chip" + (who.includes(me) ? " mine" : ""), title: who.join(", "), onclick: () => react(m, e) }, e, h("b", {}, who.length)))),
            h("div", { class: "cm-cmsg-links" },
              m.edited ? h("small", { class: "cm-cmsg-edited" }, "Edited") : null,
              h("button", { type: "button", class: "cm-link", onclick: () => { st.replyTo = { id: m.id, name: m.mine ? "yourself" : m.name, text: m.text || "a photo" }; paintSide(); } }, "Reply"),
              m.mine && m.text ? h("button", { type: "button", class: "cm-link", onclick: () => { st.editing = m.id; paintSide(); } }, "Edit") : null)),
          st.pick === m.id ? h("div", { class: "cm-cmsg-pick" }, ROOM_EMOJI.map(e => h("button", { type: "button", onclick: () => react(m, e) }, e))) : null);
      };
      const list = h("div", { class: "cm-side-list" }, st.chat.length ? st.chat.map(msgEl) : h("p", { class: "cm-empty" }, "Chat here stays in this call."));
      const replying = st.replyTo ? h("div", { class: "cm-cmsg-replying" }, h("span", {}, "Replying to ", h("b", {}, st.replyTo.name), ": ", st.replyTo.text.slice(0, 60)), h("button", { type: "button", class: "cm-x", "aria-label": "Cancel reply", onclick: () => { st.replyTo = null; paintSide(); } }, "×")) : null;
      const photoPrev = st.photo ? h("div", { class: "cm-chat-prev" }, h("img", { src: st.photo, alt: "Photo to send" }), h("button", { type: "button", class: "cm-x", "aria-label": "Remove photo", onclick: () => { st.photo = null; paintSide(); } }, "×")) : null;
      put(side, head("Chat"), list, replying, photoPrev, h("div", { class: "cm-side-send" },
        h("button", { type: "button", class: "cm-chat-pic", "aria-label": "Add a photo", "data-tip": "Add a photo", onclick: () => pick.click() }, svgIcon('<rect x="3" y="5" width="18" height="14" rx="2" fill="none" stroke="currentColor" stroke-width="1.7"/><circle cx="9" cy="10" r="1.8" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="m4 17 5-4.5 3.5 3 3-2.5 4.5 4" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/>')),
        pick, inp, h("button", { type: "button", class: "cm-btn sm", onclick: go }, "Send")));
      list.scrollTop = list.scrollHeight; setTimeout(() => inp.focus(), 0);
    }
    if (st.panel === "people") {
      const ps = Object.values(co.participants() || {});
      put(side, head(`In the room · ${ps.length}`),
        S.admin ? h("div", { class: "cm-side-host" }, h("button", { type: "button", class: "cm-btn sm", onclick: muteAll }, "Mute everyone"), h("button", { type: "button", class: "cm-ghost", onclick: () => { st.panel = "breakout"; paintSide(); } }, "Breakouts")) : null,
        h("div", { class: "cm-side-list" }, ps.map(p => h("div", { class: "cm-person-row" },
          h("span", {}, st.hands.has(p.session_id) ? "✋ " : "", p.local ? me + " (you)" : (p.user_name || "Someone"), p.owner ? h("small", {}, " host") : null),
          S.admin && !p.local ? h("span", { class: "cm-prow-tools" },
            h("button", { type: "button", class: "cm-link", onclick: () => co.updateParticipant(p.session_id, { setAudio: false }) }, "Mute"),
            h("button", { type: "button", class: "cm-link", onclick: () => { if (confirm(`Remove ${p.user_name || "him"} from the call?`)) co.updateParticipant(p.session_id, { eject: true }); } }, "Remove")) : null))));
    }
    if (st.panel === "breakout" && S.admin) {
      const men = Object.values(co.participants() || {}).filter(p => !p.local);
      let count = Math.min(Math.max(2, Math.round(men.length / 3)), 6), mins = 10, plan = [];
      const shuffle = () => { const a = men.slice().sort(() => Math.random() - .5); plan = Array.from({ length: count }, () => []); a.forEach((p, i) => plan[i % count].push(p)); draw(); };
      const body = h("div", { class: "cm-side-list" });
      const draw = () => put(body,
        h("label", { class: "cm-bk-row" }, "Rooms", h("select", { onchange: e => { count = +e.target.value; shuffle(); } }, [2, 3, 4, 5, 6].map(n => h("option", { value: n, selected: n === count }, n)))),
        h("label", { class: "cm-bk-row" }, "Minutes", h("select", { onchange: e => { mins = +e.target.value; } }, [5, 10, 15, 20, 30].map(n => h("option", { value: n, selected: n === mins }, n)))),
        plan.map((r, i) => h("div", { class: "cm-bk-room" }, h("b", {}, `Room ${i + 1}`), r.length ? r.map(p => h("button", { type: "button", class: "cm-bk-man", title: "Tap to move to the next room", onclick: () => { plan[i] = plan[i].filter(x => x !== p); plan[(i + 1) % count].push(p); draw(); } }, p.user_name || "Someone")) : h("small", {}, "Nobody yet"))),
        h("div", { class: "cm-row" },
          h("button", { type: "button", class: "cm-ghost", onclick: shuffle }, "Shuffle"),
          h("button", { type: "button", class: "cm-btn sm", disabled: !men.length, onclick: async e => { e.target.disabled = true; try { await startBreakouts(plan.filter(r => r.length), mins); st.panel = ""; paintSide(); paintBar(); } catch (x) { toast(x.message || niceError(x)); e.target.disabled = false; } } }, "Open the rooms")),
        st.endsAt ? h("div", { class: "cm-bk-visit" }, h("small", {}, "Drop in on a room"), Array.from({ length: st.bkRooms || 0 }, (_, i) => h("button", { type: "button", class: "cm-ghost", onclick: () => visitRoom(i + 1) }, `Room ${i + 1}`)), h("button", { type: "button", class: "cm-link", onclick: endBreakouts }, "Bring everyone back")) : null,
        men.length ? null : h("p", { class: "cm-empty" }, "Breakouts open once the men are in the room."));
      put(side, head("Breakout rooms"), body);
      shuffle();
    }
  };
  // Host menu on a man's tile: mute him or remove him
  function tileMenu(id, el) {
    const old = el.querySelector(".cm-cmenu"); if (old) return old.remove();
    const p = Object.values(co.participants() || {}).find(x => x.session_id === id) || {};
    const m = h("div", { class: "cm-cmenu cm-tilemenu", onclick: e => e.stopPropagation() },
      h("button", { type: "button", onclick: () => { co.updateParticipant(id, { setAudio: false }); m.remove(); } }, "Mute " + (p.user_name || "him")),
      h("button", { type: "button", onclick: () => { m.remove(); if (confirm(`Remove ${p.user_name || "him"} from the call?`)) co.updateParticipant(id, { eject: true }); } }, "Remove from the call"));
    el.append(m);
  }
  async function muteAll() { try { co.updateParticipants({ "*": { setAudio: false } }); toast("Everyone's muted ✓"); } catch (x) { toast(niceError(x)); } }

  // ---------- the controls
  const btn = (label, icon, on, click, extra) => h("button", { type: "button", class: "cm-cbtn" + (on ? " on" : "") + (extra || ""), onclick: click }, h("span", { class: "cm-cico" }, svgIcon(RI[icon] || "")), h("span", {}, label));
  const setBlur = async on => setBg(on === true ? "blur" : on === false ? "none" : on);
  const setBg = async mode => {
    const proc = mode === "blur" ? { type: "background-blur", config: { strength: 1 } } : { type: "none" };
    try { await co.updateInputSettings({ video: { processor: proc } }); st.bg = mode; st.blur = mode !== "none"; paintLobby(); }
    catch (e) { console.warn("[Cairn] blur", e); st.noBlur = (e && e.message) || "unknown"; st.blur = false; try { localStorage.setItem("cairnBlur", "0"); } catch (x) {} toast("Blur background didn't start" + blurHint + "."); }
    paintBar();
  };
  // ---------- devices: camera, mic, speakers. Remembered for next week.
  st.dev = { videoinput: [], audioinput: [], audiooutput: [] }; st.cur = {};
  try { st.cur = JSON.parse(localStorage.getItem("cairnDevices") || "{}"); } catch (e) {}
  const saveDev = () => { try { localStorage.setItem("cairnDevices", JSON.stringify(st.cur)); } catch (e) {} };
  const loadDevices = async () => {
    try {
      const { devices } = await co.enumerateDevices();
      st.dev = { videoinput: [], audioinput: [], audiooutput: [] };
      (devices || []).forEach(d => { if (st.dev[d.kind] && d.deviceId && !st.dev[d.kind].some(x => x.deviceId === d.deviceId)) st.dev[d.kind].push(d); });
      const inNow = co.getInputDevices ? await co.getInputDevices() : {};
      if (inNow && inNow.camera && inNow.camera.deviceId) st.cur.videoinput = inNow.camera.deviceId;
      if (inNow && inNow.mic && inNow.mic.deviceId) st.cur.audioinput = inNow.mic.deviceId;
    } catch (e) {}
  };
  const devName = (d, i) => (d.label || "").replace(/\s*\([0-9a-f]{4}:[0-9a-f]{4}\)\s*$/i, "") || (d.kind === "videoinput" ? "Camera " : d.kind === "audioinput" ? "Microphone " : "Speakers ") + (i + 1);
  const pickDevice = async (kind, id) => {
    st.cur[kind] = id; saveDev();
    try {
      if (kind === "videoinput") await co.setInputDevicesAsync({ videoDeviceId: id });
      if (kind === "audioinput") await co.setInputDevicesAsync({ audioDeviceId: id });
      if (kind === "audiooutput") document.querySelectorAll(".cm-room audio, .cm-room-sfx").forEach(a => a.setSinkId && a.setSinkId(id).catch(() => {}));
    } catch (x) { toast("Couldn't switch to that one. Is it plugged in?"); }
    paintLobby(); paintBar();
  };
  const canPickSpeaker = typeof HTMLMediaElement !== "undefined" && "setSinkId" in HTMLMediaElement.prototype;
  // A short, soft two-note chime for testing speakers, made right here so there's no file to load
  const chimeUrl = (() => {
    const rate = 22050, len = Math.floor(rate * 1.1), buf = new DataView(new ArrayBuffer(44 + len * 2));
    const w = (o, str) => [...str].forEach((c, i) => buf.setUint8(o + i, c.charCodeAt(0)));
    w(0, "RIFF"); buf.setUint32(4, 36 + len * 2, true); w(8, "WAVE"); w(12, "fmt "); buf.setUint32(16, 16, true); buf.setUint16(20, 1, true); buf.setUint16(22, 1, true);
    buf.setUint32(24, rate, true); buf.setUint32(28, rate * 2, true); buf.setUint16(32, 2, true); buf.setUint16(34, 16, true); w(36, "data"); buf.setUint32(40, len * 2, true);
    for (let i = 0; i < len; i++) { const t = i / rate; const n1 = Math.sin(2 * Math.PI * 523.25 * t) * Math.exp(-4 * t); const n2 = t > .22 ? Math.sin(2 * Math.PI * 783.99 * (t - .22)) * Math.exp(-4 * (t - .22)) : 0; buf.setInt16(44 + i * 2, Math.max(-1, Math.min(1, (n1 + n2) * .32)) * 32767, true); }
    return URL.createObjectURL(new Blob([buf], { type: "audio/wav" }));
  })();
  const testSpeakers = async () => { const a = new Audio(chimeUrl); a.className = "cm-room-sfx"; if (st.cur.audiooutput && a.setSinkId) { try { await a.setSinkId(st.cur.audiooutput); } catch (e) {} } a.play().catch(() => {}); };
  const devSelect = kind => h("select", { class: "cm-dev", "aria-label": kind, onchange: e => pickDevice(kind, e.target.value) },
    st.dev[kind].length ? st.dev[kind].map((d, i) => h("option", { value: d.deviceId, selected: d.deviceId === st.cur[kind] }, devName(d, i))) : h("option", {}, "Default"));
  const devList = kind => st.dev[kind].map((d, i) => h("button", { type: "button", class: "cm-devpick", onclick: () => { camMenu = micMenu = false; pickDevice(kind, d.deviceId); } }, (d.deviceId === st.cur[kind] ? "✓ " : "") + devName(d, i)));
  // The mic meter: a bar that moves when he talks
  st.level = 0;
  co.on("local-audio-level", e => { st.level = (e && e.audioLevel) || 0; const m = document.querySelectorAll(".cm-meter i"); m.forEach(x => x.style.transform = `scaleX(${Math.min(1, st.level * 4)})`); });

  let camMenu = false, reactMenu = false, micMenu = false;
  function paintBar() {
    const lp = (co.participants() || {}).local || {};
    const micOn = !!lp.audio, camOn = !!lp.video, hand = st.hands.has(lp.session_id);
    put(bar,
      h("div", { class: "cm-cgroup" },
        h("div", { class: "cm-cwrap" },
          btn(micOn ? "Mute" : "Unmute", micOn ? "mic" : "micOff", !micOn, () => co.setLocalAudio(!micOn), micOn ? "" : " off"),
          h("button", { type: "button", class: "cm-cmenu-btn", "aria-label": "Mic and speaker options", "data-tip": "Mic and speakers", onclick: () => { micMenu = !micMenu; camMenu = reactMenu = false; if (micMenu) loadDevices().then(paintBar); paintBar(); } }, "▾"),
          micMenu ? h("div", { class: "cm-cmenu" },
            h("small", { class: "cm-cmenu-h" }, "Microphone"), devList("audioinput"),
            canPickSpeaker ? [h("small", { class: "cm-cmenu-h" }, "Speakers"), devList("audiooutput"), h("button", { type: "button", onclick: testSpeakers }, "▸ Play a test sound")] : null) : null),
        h("div", { class: "cm-cwrap" },
          btn(camOn ? "Camera" : "Camera off", camOn ? "cam" : "camOff", !camOn, () => co.setLocalVideo(!camOn), camOn ? "" : " off"),
          h("button", { type: "button", class: "cm-cmenu-btn", "aria-label": "Camera options", "data-tip": "Camera and blur", onclick: () => { camMenu = !camMenu; reactMenu = micMenu = false; if (camMenu) loadDevices().then(paintBar); paintBar(); } }, "▾"),
          camMenu ? h("div", { class: "cm-cmenu" },
            canBlur && !st.noBlur ? [
              h("button", { type: "button", onclick: () => { camMenu = false; setBg(st.bg === "blur" ? "none" : "blur"); } }, st.bg === "blur" ? "✓ Background blurred (tap to turn off)" : "Blur background")] : h("p", {}, isPhone() ? "Blur background isn't available in phone browsers. On iPhone, use Control Center: swipe down from the top right, tap Video Effects, then Portrait." : `Blur background didn't start here${blurHint}. Daily said: ${st.noBlur || "not supported"}.`),
            st.dev.videoinput.length > 1 ? [h("small", { class: "cm-cmenu-h" }, "Camera"), devList("videoinput")] : null) : null)),
      h("div", { class: "cm-cgroup" },
        canShare ? btn(lp.screen ? "Stop sharing" : "Share", "share", !!lp.screen, () => lp.screen ? co.stopScreenShare() : co.startScreenShare()) : null,
        btn(hand ? "Lower hand" : "Raise hand", "hand", hand, () => { const on = !hand; on ? st.hands.add(lp.session_id) : st.hands.delete(lp.session_id); send({ t: "hand", on, name: me }); paintAll(); }),
        h("div", { class: "cm-cwrap" }, btn("React", "smile", reactMenu, () => { reactMenu = !reactMenu; camMenu = micMenu = false; paintBar(); }),
          reactMenu ? h("div", { class: "cm-cmenu cm-emojis" }, ROOM_EMOJI.map(e => h("button", { type: "button", onclick: () => { reactMenu = false; send({ t: "react", e }); floatEmoji(lp.session_id, e); paintBar(); } }, e))) : null),
        btn("Chat", "chat", st.panel === "chat", () => { st.panel = st.panel === "chat" ? "" : "chat"; paintSide(); paintBar(); }, st.unread ? " dot" : ""),
        btn("People", "people", st.panel === "people", () => { st.panel = st.panel === "people" ? "" : "people"; paintSide(); paintBar(); }),
        S.admin && st.where === "main" ? btn("Mute all", "muteAll", false, muteAll) : null,
        S.admin && st.where === "main" ? btn("Breakouts", "rooms", st.panel === "breakout", () => { st.panel = st.panel === "breakout" ? "" : "breakout"; paintSide(); paintBar(); }) : null,
        S.admin && st.where === "main" ? btn(st.rec ? "Stop rec" : "Record", "rec", st.rec, () => { try { st.rec ? co.stopRecording() : co.startRecording(); } catch (x) { toast(niceError(x)); } }) : null),
      h("div", { class: "cm-cgroup" }, h("button", { type: "button", class: "cm-leave", onclick: () => { co.leave(); go("#s=gathering"); } }, "Leave")));
  }

  co.on("participant-joined", paintAll); co.on("participant-updated", paintAll); co.on("participant-left", paintAll);
  co.on("track-started", paintAll); co.on("track-stopped", paintAll);
  co.on("recording-started", () => { st.rec = true; recDot.hidden = false; paintBar(); });
  co.on("recording-stopped", () => { st.rec = false; recDot.hidden = true; paintBar(); });
  co.on("input-settings-error", e => { console.warn("[Cairn] input", e); st.blur = false; st.noBlur = (e && e.errorMsg) || "input settings error"; paintBar(); });
  co.on("error", e => toast((e && e.errorMsg) || "The room hit a snag. Try leaving and joining again."));
  // If this computer can't run the blur, say so plainly instead of pretending it worked
  co.on("nonfatal-error", e => { if (e && /video-processor|input-settings/.test(e.type || "")) { console.warn("[Cairn] blur", e); st.blur = false; st.noBlur = e.errorMsg || e.type; try { localStorage.setItem("cairnBlur", "0"); } catch (x) {} paintBar(); toast("Blur background didn't start" + blurHint + "."); } });
  co.on("left-meeting", () => { if (!moving) go("#s=gathering"); });

  async function joinNow() {
    await co.join({ url: st.url, token: st.token, userName: me, startAudioOff: st.micOn !== true, startVideoOff: st.camOff === true });
    try { co.startRemoteParticipantsAudioLevelObserver && co.startRemoteParticipantsAudioLevelObserver(150); co.startLocalAudioLevelObserver && co.startLocalAudioLevelObserver(150); } catch (e) {}
    if (st.bg !== "none" && canBlur) setBg(st.bg);
    paintAll();
  }

  // The mirror follows the camera, so blur and the backdrop show here before he goes in
  function paintLobby() {
    const v = stage.querySelector(".cm-lobby-v"); if (!v) return;
    const lp = (co.participants() || {}).local, vt = lp && lp.tracks && lp.tracks.video && lp.tracks.video.persistentTrack;
    if (vt && (!v.srcObject || v.srcObject.getVideoTracks()[0] !== vt)) { v.muted = true; v.srcObject = new MediaStream([vt]); }
    if (typeof paintPre === "function") paintPre();
  }
  co.on("participant-updated", paintLobby); co.on("track-started", paintLobby); co.on("input-settings-updated", () => setTimeout(paintLobby, 50));
  // ---------- before going in: a clean mirror like Zoom or Meet, with the gear tucked behind Settings
  st.camOff = false; st.micOn = false;
  const mirrorV = h("video", { autoplay: true, playsinline: true, class: "cm-lobby-v" });
  const pre = h("div", { class: "cm-pre-ctl" });
  const gear = h("div", { class: "cm-pre-gear", hidden: true });
  var paintPre = () => {
    put(pre,
      h("button", { type: "button", class: "cm-pre-b" + (st.micOn ? "" : " off"), "aria-label": st.micOn ? "Mute" : "Unmute", "data-tip": st.micOn ? "Mic on · tap to mute" : "Muted · tap to unmute", onclick: () => { st.micOn = !st.micOn; try { co.setLocalAudio(st.micOn); } catch (e) {} paintPre(); } }, svgIcon(RI[st.micOn ? "mic" : "micOff"])),
      h("button", { type: "button", class: "cm-pre-b" + (st.camOff ? " off" : ""), "aria-label": st.camOff ? "Turn camera on" : "Turn camera off", "data-tip": st.camOff ? "Camera off · tap to turn on" : "Camera on · tap to turn off", onclick: () => { st.camOff = !st.camOff; try { co.setLocalVideo(!st.camOff); } catch (e) {} mirrorBox.classList.toggle("off", st.camOff); paintPre(); } }, svgIcon(RI[st.camOff ? "camOff" : "cam"])),
      canBlur ? h("button", { type: "button", class: "cm-pre-b" + (st.bg === "blur" ? " on" : ""), "aria-label": "Blur background", "data-tip": st.bg === "blur" ? "Background blurred · tap to turn off" : "Blur your background", onclick: () => setBg(st.bg === "blur" ? "none" : "blur") }, svgIcon(RI.blur)) : null,
      h("button", { type: "button", class: "cm-pre-b" + (gear.hidden ? "" : " on"), "aria-label": "Audio and video settings", "data-tip": gear.hidden ? "Camera, mic and speakers" : "Hide settings", onclick: () => { gear.hidden = !gear.hidden; if (!gear.hidden) loadDevices().then(paintGear); paintPre(); } }, svgIcon(RI.gear)));
  };
  const rowEl = (label, ctl, extra) => h("label", { class: "cm-pre-row" }, h("small", {}, label), ctl, extra || null);
  const paintGear = () => put(gear,
    rowEl("Camera", devSelect("videoinput")),
    rowEl("Microphone", devSelect("audioinput"), h("span", { class: "cm-meter", title: "Talk and watch it move" }, h("i"))),
    canPickSpeaker ? rowEl("Speakers", h("div", { class: "cm-lrow-pair" }, devSelect("audiooutput"), h("button", { type: "button", class: "cm-link", onclick: e => { e.preventDefault(); testSpeakers(); } }, "Test"))) : null,
    !canBlur && isPhone() ? h("p", { class: "cm-live-tip" }, "On iPhone, blur from Control Center: swipe down from the top right, tap Video Effects, then Portrait.") : null);
  const mirrorBox = h("div", { class: "cm-lobby-vid" }, mirrorV,
    h("div", { class: "cm-lobby-off" }, h("b", {}, me.charAt(0).toUpperCase()), h("span", {}, "Camera's off")),
    h("span", { class: "cm-tfoot" }, me), pre);
  put(stage, h("div", { class: "cm-lobby" },
    mirrorBox,
    h("div", { class: "cm-lobby-side" },
      h("p", { class: "eyebrow" }, "The gathering"), h("h2", {}, "Ready to ", h("em", {}, "come in?")),
      h("button", { type: "button", class: "cm-btn cm-live-join", onclick: async e => { e.target.disabled = true; e.target.textContent = "Joining…"; try { put(stage, shellEl); await joinNow(); } catch (x) { put(stage, h("div", { class: "cm-note" }, h("p", {}, niceError(x)), h("a", { class: "cm-btn sm", href: "#s=gathering" }, "Back"))); } } }, "Join")),
    gear));
  paintPre(); paintGear();
  try {
    await co.startCamera({ url: st.url, token: st.token });
    try { co.setLocalAudio(false); } catch (e) {}
    if (st.cur.videoinput || st.cur.audioinput) { try { await co.setInputDevicesAsync({ ...(st.cur.videoinput ? { videoDeviceId: st.cur.videoinput } : {}), ...(st.cur.audioinput ? { audioDeviceId: st.cur.audioinput } : {}) }); } catch (e) {} }
    try { co.startLocalAudioLevelObserver && co.startLocalAudioLevelObserver(100); } catch (e) {}
    await loadDevices(); paintGear(); paintLobby();
  } catch (e) { /* the mirror is a nice-to-have; joining still works */ }
  if (navigator.mediaDevices && navigator.mediaDevices.addEventListener) {
    const onChange = () => loadDevices().then(() => { if (stage.contains(gear)) paintGear(); paintBar(); });
    navigator.mediaDevices.addEventListener("devicechange", onChange);
    S.viewUnsubs.push(() => navigator.mediaDevices.removeEventListener("devicechange", onChange));
  }
}

// Passes: a signed token per man, made right here in Jason's browser with his Daily key
const b64u = b => btoa(String.fromCharCode(...new Uint8Array(b))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const b64s = o => b64u(new TextEncoder().encode(JSON.stringify(o)));
async function signPass(key, claims) {
  const head = b64s({ alg: "HS256", typ: "JWT" }), body = b64s(claims);
  const k = await crypto.subtle.importKey("raw", new TextEncoder().encode(key), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", k, new TextEncoder().encode(head + "." + body));
  return head + "." + body + "." + b64u(sig);
}
const roomOf = url => { try { const u = new URL(url); return /\.daily\.co$/.test(u.hostname) ? u.pathname.replace(/^\/+|\/+$/g, "") : ""; } catch (e) { return ""; } };
async function makePasses(cfg, secret, only) {
  const room = roomOf(cfg.url); if (!room || !secret.key || !secret.domain) throw new Error("Add the room link, your Daily key and your domain ID first.");
  const now = Math.floor(Date.now() / 1000), stay = ((cfg.minutes || 90) + 30) * 60;
  const uids = only || [...new Set([...Object.keys(S.profiles), S.user.uid])];
  for (const uid of uids) {
    const host = uid === S.user.uid && S.admin;
    const claims = { r: room, d: secret.domain, iat: now, exp: now + 400 * 864e2, u: (S.profiles[uid] && S.profiles[uid].name) || (host && S.profile && S.profile.name) || "Member", ud: uid, o: host, eje: stay, ...(host ? { er: "cloud", sr: !!cfg.record } : {}) };
    await setDoc(gdoc("passes", uid), { token: await signPass(secret.key, claims), madeAt: serverTimestamp() });
  }
  return uids.length;
}
function liveSetupCard() {
  const card = h("div", { class: "cm-card flat cm-livecfg" }, h("h2", {}, "Wednesday room"), h("p", { class: "cm-empty" }, "Loading…"));
  (async () => {
    let cfg = {}, secret = {};
    try { const c = await getDoc(gdoc("live", "config")); if (c.exists()) cfg = c.data(); } catch (e) {}
    try { const k = await getDoc(doc(db, "hostkeys", "daily")); if (k.exists()) secret = k.data(); } catch (e) {}
    const url = h("input", { type: "url", placeholder: "https://cairnmen.daily.co/founding", value: cfg.url || "" });
    const day = h("select", {}, DAYS.map((d, i) => h("option", { value: i, selected: (cfg.day ?? 3) === i }, d)));
    const time = h("input", { type: "time", value: cfg.time || "19:00" });
    const mins = h("input", { type: "number", min: 30, max: 240, step: 15, value: cfg.minutes || 90 });
    const tz = h("select", {}, TZS.map(([z, l]) => h("option", { value: z, selected: (cfg.tz || "America/New_York") === z }, l)));
    const rec = h("input", { type: "checkbox", checked: cfg.record !== false });
    const key = h("input", { type: "password", placeholder: secret.key ? "Saved ••••" + secret.key.slice(-4) + " (paste to replace)" : "Paste your Daily API key", autocomplete: "off" });
    const dom = h("input", { type: "text", placeholder: "Domain ID (looks like 30f866c3-9123-…)", value: secret.domain || "", autocomplete: "off" });
    const msg = h("p", { class: "cm-err", role: "status" });
    const find = h("button", { type: "button", class: "cm-link", onclick: async () => {
      const k = key.value.replace(/\s+/g, "") || secret.key; if (!k) { msg.textContent = "Paste your Daily key first."; return; }
      msg.textContent = "Looking it up…";
      try { const r = await fetch("https://api.daily.co/v1/", { headers: { Authorization: "Bearer " + k } }); const j = await r.json(); if (j.domain_id) { dom.value = j.domain_id; msg.textContent = "Found it ✓"; } else msg.textContent = `Daily said: ${j.info || j.error || "no domain ID"} (status ${r.status}). Paste the whole key again, all 64 characters.`; }
      catch (e) { msg.textContent = "Daily wouldn't answer from the browser. Use the Terminal line below instead."; }
    } }, "Find it for me");
    const save = h("button", { type: "button", class: "cm-btn sm", onclick: async () => {
      msg.textContent = "";
      const u = url.value.trim();
      if (!roomOf(u)) { msg.textContent = "The room link should look like https://cairnmen.daily.co/your-room"; return; }
      const next = { url: u, day: +day.value, time: time.value || "19:00", minutes: Math.max(30, Math.min(240, +mins.value || 90)), tz: tz.value, record: rec.checked, updatedAt: serverTimestamp() };
      const sec = { key: key.value.replace(/\s+/g, "") || secret.key || "", domain: dom.value.trim() };
      save.disabled = true;
      try {
        await setDoc(gdoc("live", "config"), next);
        if (sec.key && sec.domain) {
          await setDoc(doc(db, "hostkeys", "daily"), { key: sec.key, domain: sec.domain });
          secret = sec; key.value = ""; key.placeholder = "Saved ••••" + sec.key.slice(-4) + " (paste to replace)";
          const n = await makePasses(next, sec);
          msg.textContent = `Saved ✓ Passes ready for ${n} ${n === 1 ? "man" : "men"}, including yours.`;
        } else msg.textContent = "Saved ✓ Add your Daily key and domain ID to make the passes.";
        cfg = next;
      } catch (x) { msg.textContent = niceError(x); }
      save.disabled = false;
    } }, "Save and make passes");
    const row = (label, ...el) => h("label", { class: "cm-lc-row" }, h("span", {}, label), ...el);
    put(card, h("h2", {}, "Wednesday room"),
      h("p", { class: "cm-small" }, "The men see the gathering card under Gathering (and at the top of Base Camp) with RSVP and a Join button that opens 15 minutes early. Each man gets his own pass, so only your group can get in. Yours has the host controls (mute everyone, remove someone, record)."),
      row("Room link", url),
      h("div", { class: "cm-lc-grid" }, row("Day", day), row("Starts", time), row("Minutes", mins), row("Time zone", tz)),
      h("label", { class: "cm-lc-check" }, rec, h("span", {}, "Record each session automatically for the recap (about $1 to $2 per session, paid to Daily)")),
      h("p", { class: "cm-label" }, "Your Daily key"), key,
      h("div", { class: "cm-lc-dom" }, dom, find),
      h("details", { class: "cm-lc-help" }, h("summary", {}, "Where do I find these?"),
        h("ol", {},
          h("li", {}, "Room link: in https://dashboard.daily.co go to Rooms, Create room. Name it after the group, set Privacy to Private, Max participants 15, Recording to Cloud. Copy its link."),
          h("li", {}, "Daily key: Developers in the dashboard. Only you can read it here. It's never in the website's code."),
          h("li", {}, "Domain ID: tap Find it for me. If that doesn't work, paste this in your Mac's Terminal with your key in place of KEY, and copy the domain_id it shows."),
          h("code", {}, 'curl -H "Authorization: Bearer KEY" https://api.daily.co/v1/'))),
      h("div", { class: "cm-row" }, save), msg);
    // New men get their pass the next time Jason opens Host
    if (cfg.url && secret.key && secret.domain) {
      try {
        const have = new Set((await getDocs(gcol("passes"))).docs.map(d => d.id));
        const missing = [...new Set([...Object.keys(S.profiles), S.user.uid])].filter(u => !have.has(u));
        if (missing.length) { await makePasses(cfg, secret, missing); msg.textContent = `Made passes for ${missing.length} new ${missing.length === 1 ? "man" : "men"} ✓`; }
      } catch (e) {}
    }
  })();
  return card;
}

// ---------------------------------------------------------------- MEMBERS
function renderMembers() {
  const list = h("div", { class: "cm-people", "data-needs-profiles": true });
  const paint = () => {
    const people = Object.entries(S.profiles).sort((a, b) => (a[1].name || "").localeCompare(b[1].name || ""));
    put(list, ...people.map(([uid, p]) => h("div", { class: "cm-person" },
      avatar(uid, 56),
      h("div", { class: "cm-person-txt" }, h("b", {}, p.name || "A member", uid === S.user.uid ? " (you)" : ""), p.bio ? h("p", {}, p.bio) : null),
      uid !== S.user.uid ? h("button", { class: "cm-btn sm", onclick: () => openDM(uid) }, "Message") : null)));
  };
  list.addEventListener("profiles", paint); paint();
  shell("members", h("div", { class: "cm-main" },
    h("header", { class: "cm-space-head" }, h("p", { class: "eyebrow" }, "Your group"), h("h1", {}, "The men ", h("em", {}, "you're walking with."))),
    list));
}

// ---------------------------------------------------------------- MESSAGES
const chatTitle = c => c.name || c.members.filter(u => u !== S.user.uid).map(nameOf).join(", ") || "Just you";

async function openDM(uid) {
  const pair = [S.user.uid, uid].sort();
  const existing = S.chats.find(c => !c.name && c.members.length === 2 && c.members.includes(uid));
  if (existing) return go("#c=" + encodeURIComponent(existing.id));
  const id = "dm_" + pair.join("_");
  try {
    await setDoc(gdoc("chats", id), { members: pair, name: "", createdBy: S.user.uid, createdAt: serverTimestamp(), lastAt: serverTimestamp(), lastText: "", lastUid: "", seen: {} });
  } catch (x) { /* already exists and we can open it */ }
  go("#c=" + encodeURIComponent(id));
}

function renderInbox() {
  const list = h("div", { class: "cm-inbox", "data-needs-chats": true, "data-needs-profiles": true });
  const paint = () => {
    if (!S.chats.length) { put(list, h("p", { class: "cm-empty" }, "No conversations yet. Message someone from the Members tab, or start a group chat.")); return; }
    put(list, ...S.chats.map(c => h("a", { class: "cm-thread" + (unread(c) ? " unread" : ""), href: "#c=" + encodeURIComponent(c.id) },
      c.members.length > 2 || c.name ? h("span", { class: "cm-av cm-av-group", style: "--s:48px" }, "✦") : avatar(c.members.find(u => u !== S.user.uid) || S.user.uid, 48),
      h("div", { class: "cm-thread-txt" },
        h("b", {}, chatTitle(c)),
        h("p", {}, c.lastText ? (c.lastUid === S.user.uid ? "You: " : "") + c.lastText : "No messages yet")),
      h("small", {}, c.lastText ? when(c.lastAt) : ""))));
  };
  list.addEventListener("chats", paint); list.addEventListener("profiles", paint); paint();
  shell("messages", h("div", { class: "cm-main" },
    h("header", { class: "cm-space-head cm-row-head" }, h("div", {}, h("p", { class: "eyebrow" }, "Private"), h("h1", {}, "Messages")),
      h("a", { class: "cm-btn sm", href: "#new" }, "New group chat")),
    list));
}

function renderNewChat() {
  const picked = new Set();
  const name = h("input", { type: "text", maxlength: 60, placeholder: "Name the chat (optional)" });
  const msg = h("p", { class: "cm-err" });
  const others = Object.entries(S.profiles).filter(([u]) => u !== S.user.uid).sort((a, b) => (a[1].name || "").localeCompare(b[1].name || ""));
  const boxes = others.map(([uid, p]) => h("label", { class: "cm-pickrow" },
    h("input", { type: "checkbox", onchange: e => { e.target.checked ? picked.add(uid) : picked.delete(uid); } }), avatar(uid, 36), h("span", {}, p.name)));
  const btn = h("button", {
    class: "cm-btn", onclick: async () => {
      if (picked.size < 1) { msg.textContent = "Pick at least one person."; return; }
      if (picked.size === 1 && !name.value.trim()) return openDM([...picked][0]);
      btn.disabled = true;
      try {
        const ref = await addDoc(gcol("chats"), { members: [S.user.uid, ...picked], name: name.value.trim() || "", createdBy: S.user.uid, createdAt: serverTimestamp(), lastAt: serverTimestamp(), lastText: "", lastUid: "", seen: {} });
        go("#c=" + encodeURIComponent(ref.id));
      } catch (x) { msg.textContent = niceError(x); btn.disabled = false; }
    }
  }, "Start chat");
  shell("messages", h("div", { class: "cm-main" },
    h("a", { class: "cm-back", href: "#messages" }, "← Messages"),
    h("header", { class: "cm-space-head" }, h("h1", {}, "New ", h("em", {}, "group chat"))),
    h("div", { class: "cm-card flat" }, name, h("p", { class: "cm-label" }, "Who's in it"), boxes.length ? boxes : h("p", { class: "cm-empty" }, "No other members yet."), btn, msg)));
}

function renderChat(id) {
  const c0 = S.chats.find(c => c.id === id);
  const head = h("header", { class: "cm-chat-head", "data-needs-chats": true, "data-needs-profiles": true });
  const list = h("div", { class: "cm-msgs", "aria-live": "polite" });
  let replyTo = null, image = null;
  const replyBar = h("div", { class: "cm-replybar", hidden: true });
  const imgPrev = h("div", { class: "cm-imgprev" });
  const ta = h("textarea", { rows: 1, maxlength: 4000, placeholder: "Message…" });
  const msg = h("p", { class: "cm-err" });

  const chat = () => S.chats.find(c => c.id === id) || c0;
  const paintHead = () => {
    const c = chat();
    if (!c) { put(head, h("a", { class: "cm-back", href: "#messages" }, "← Messages"), h("p", {}, "Opening…")); return; }
    const group = c.members.length > 2 || c.name;
    put(head, h("a", { class: "cm-back", href: "#messages", "aria-label": "Back to messages" }, "←"),
      h("div", { class: "cm-chat-title" }, h("b", {}, chatTitle(c)),
        group ? h("small", {}, c.members.map(u => u === S.user.uid ? "You" : nameOf(u)).join(", ")) : null),
      group ? h("button", {
        class: "cm-link", onclick: async () => {
          if (!confirm("Leave this group chat?")) return;
          try { await updateDoc(gdoc("chats", id), { members: arrayRemove(S.user.uid) }); go("#messages"); } catch (x) { toast(niceError(x)); }
        }
      }, "Leave") : null);
  };
  head.addEventListener("chats", paintHead); head.addEventListener("profiles", paintHead); paintHead();

  const markSeen = () => { updateDoc(gdoc("chats", id), { [`seen.${S.user.uid}`]: serverTimestamp() }).catch(() => {}); };
  const showReply = () => {
    clear(replyBar); replyBar.hidden = !replyTo;
    if (replyTo) replyBar.append(h("div", {}, h("small", {}, "Replying to ", nameOf(replyTo.uid)), h("p", {}, replyTo.text)), h("button", { class: "cm-x", "aria-label": "Cancel reply", onclick: () => { replyTo = null; showReply(); } }, "×"));
  };
  const showImg = () => { clear(imgPrev); if (image) imgPrev.append(h("img", { src: image, alt: "Photo to send" }), h("button", { class: "cm-x", "aria-label": "Remove photo", onclick: () => { image = null; showImg(); } }, "×")); };

  const send = h("button", {
    class: "cm-btn sm", type: "button", onclick: async () => {
      const text = ta.value.trim();
      if (!text && !image) return;
      send.disabled = true; msg.textContent = "";
      try {
        await addDoc(gcol("chats", id, "messages"), {
          uid: S.user.uid, text, image: image || null, createdAt: serverTimestamp(), reactions: {},
          replyTo: replyTo ? { id: replyTo.id, uid: replyTo.uid, text: (replyTo.text || "Photo").slice(0, 140) } : null
        });
        await updateDoc(gdoc("chats", id), { lastAt: serverTimestamp(), lastText: (text || "📷 Photo").slice(0, 120), lastUid: S.user.uid, [`seen.${S.user.uid}`]: serverTimestamp() });
        ta.value = ""; image = null; replyTo = null; showImg(); showReply(); ta.style.height = "";
      } catch (x) { msg.textContent = niceError(x); }
      send.disabled = false; ta.focus({ preventScroll: true });
    }
  }, "Send");
  ta.addEventListener("input", () => { ta.style.height = "auto"; ta.style.height = Math.min(ta.scrollHeight, 160) + "px"; });

  shell("messages", h("div", { class: "cm-main cm-chat" }, head, list,
    h("div", { class: "cm-chat-compose" }, replyBar, imgPrev,
      h("div", { class: "cm-chat-row" }, photoPicker(async f => { try { image = await compress(f, 1400); showImg(); } catch (x) { msg.textContent = x.message; } }), emojiBtn(ta), ta, send), msg)));

  let first = true;
  S.viewUnsubs.push(onSnapshot(query(gcol("chats", id, "messages"), orderBy("createdAt", "desc"), limit(200)), snap => {
    const nearBottom = list.scrollHeight - list.scrollTop - list.clientHeight < 120;
    const msgs = snap.docs.map(d => ({ id: d.id, ...d.data() })).reverse();
    clear(list);
    if (!msgs.length) list.append(h("p", { class: "cm-empty" }, "Say hey."));
    let prevUid = null;
    msgs.forEach(m => { list.append(messageNode(id, m, m.uid !== prevUid, r => { replyTo = r; showReply(); ta.focus(); })); prevUid = m.uid; });
    if (first || nearBottom) list.scrollTop = list.scrollHeight;
    first = false;
    markSeen();
  }, err => { put(list, h("p", { class: "cm-err" }, niceError(err))); }));
}

function messageNode(chatId, m, showName, onReply) {
  const mine = m.uid === S.user.uid;
  const ref = gdoc("chats", chatId, "messages", m.id);
  const react = reactor(ref, () => m);
  const sheet = () => openSheet({
    react, owner: m.uid, text: m.text || "",
    reply: () => onReply(m),
    save: { key: "m_" + chatId + "_" + m.id, item: { uid: m.uid, text: (m.text || "").slice(0, 400), href: "#c=" + encodeURIComponent(chatId), label: "message" } },
    edit: async () => {
      const t = prompt("Edit your message", m.text || "");
      if (t == null) return;
      try { await updateDoc(ref, { text: t.trim(), editedAt: serverTimestamp() }); } catch (x) { toast(niceError(x)); }
    },
    del: async () => { if (confirm("Delete this message?")) { try { await deleteDoc(ref); } catch (x) { toast(niceError(x)); } } },
    report: { kind: "message", where: "" }
  });
  const bubble = h("div", { class: "cm-bub", tabindex: 0, onclick: e => { if (e.target.closest("a,button")) return; if (bubble.dataset.held) { delete bubble.dataset.held; return; } sheet(); } },
    m.replyTo ? h("div", { class: "cm-quote" }, h("small", {}, nameOf(m.replyTo.uid)), h("p", {}, m.replyTo.text)) : null,
    m.text ? h("p", { class: "cm-text" }, richText(m.text)) : null,
    m.image && /^data:image\//.test(m.image) ? h("img", { class: "cm-img", src: m.image, alt: "Photo from " + nameOf(m.uid), loading: "lazy" }) : null,
    h("small", { class: "cm-time" }, when(m.createdAt)));
  longPress(bubble, sheet);
  return h("div", { class: "cm-msg" + (mine ? " mine" : "") },
    !mine && showName ? h("div", { class: "cm-msg-name" }, avatar(m.uid, 24), nameOf(m.uid)) : null,
    bubble, editedLine(m.editedAt, "msg"), reactionBar(m, react, sheet));
}

// ---------------------------------------------------------------- HOST
async function sendInvite(e, first) {
  const base = location.origin + location.pathname.replace(/community\/?(index\.html)?$/, "");
  const gmail = /@(gmail|googlemail)\.com$/i.test(e);
  const r = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      service_id: EMAILJS.serviceId, template_id: EMAILJS.templateId, user_id: EMAILJS.publicKey,
      template_params: {
        to_email: e, email: e, name: first || "there", first_name: first || "there",
        link: base + "community/#welcome",
        logo_url: base + "img/cairn-email-header-v5.png",
        assets: base + "img/",
        signin_tip: gmail ? "Once inside, just tap Continue with Google."
          : "Once inside, tap \"New here? Create an account,\" use this email address, and pick a password. You'll get a quick note to confirm it's you."
      }
    })
  });
  if (!r.ok) throw new Error(await r.text());
}
function inviteHref(e, first) {
  const link = location.origin + location.pathname + "#welcome";
  const gmail = /@(gmail|googlemail)\.com$/i.test(e);
  const body = [
    first ? `Hey ${first},` : "Hey,",
    "",
    "You're in, and I'm really glad you're here. Welcome to Cairn.",
    "",
    "Between our gatherings, we have a private space online just for our group. It's where we share reflections, comment on each other's posts, and message each other.",
    "",
    "Come on in:",
    link,
    "",
    gmail
      ? "Once inside, just tap Continue with Google."
      : "Once inside, tap \"New here? Create an account,\" use this email address, and pick a password. You'll get a quick note to confirm it's you.",
    "",
    "Then feel free to add a photo and a line about yourself so the guys know who you are.",
    "",
    "No pressure and nothing to keep up with. Just come as you are.",
    "",
    "Excited for what's ahead!!",
    "",
    "With love,",
    "Jason"
  ].join("\r\n");
  return "mailto:" + encodeURIComponent(e) + "?subject=" + encodeURIComponent("You're in! Welcome to Cairn") + "&body=" + encodeURIComponent(body);
}

function renderHost() {
  const list = h("div", { class: "cm-memlist" });
  const fname = h("input", { type: "text", placeholder: "First name", maxlength: 40, autocomplete: "off" });
  const email = h("input", { type: "email", placeholder: "Email", autocomplete: "off" });
  const msg = h("p", { class: "cm-err", role: "status" });
  let current = {};
  const markInvited = e => { setDoc(doc(db, "members", e), { invitedAt: serverTimestamp() }, { merge: true }).catch(() => {}); };
  const inviteBtn = (e, n, label, cls = "cm-btn sm") => {
    const a = h("a", { class: cls, href: inviteHref(e, n) }, label);
    a.addEventListener("click", async ev => {
      if (!(EMAILJS.publicKey && EMAILJS.serviceId && EMAILJS.templateId)) { markInvited(e); return; }
      ev.preventDefault();
      const was = a.textContent; a.textContent = "Sending…"; a.style.pointerEvents = "none";
      try { await sendInvite(e, n); markInvited(e); toast(`Invite sent to ${n || e} ✓`); }
      catch (x) { markInvited(e); location.href = inviteHref(e, n); }
      a.textContent = was; a.style.pointerEvents = "";
    });
    return a;
  };
  const add = h("button", {
    class: "cm-btn sm", onclick: async () => {
      const e = email.value.trim().toLowerCase();
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(e)) { msg.textContent = "That email doesn't look right."; return; }
      const first = fname.value.trim().split(/\s+/)[0] || "";
      const existing = current[e];
      try {
        if (!existing) {
          // Already a member of another group? Add this group to his list.
          const other = await getDoc(doc(db, "members", e));
          if (other.exists()) {
            await setDoc(doc(db, "members", e), { groups: arrayUnion(S.gid), ...(first ? { name: first } : {}) }, { merge: true });
            put(msg, `Added ${first || other.data().name || e} to ${groupName(S.group)}. He's also in another group. `, h("br"), inviteBtn(e, first || other.data().name || "", "Send the invite email"));
            email.value = ""; fname.value = ""; return;
          }
        }
        if (existing) {
          const n = first || existing.name || "";
          if (first && first !== existing.name) await setDoc(doc(db, "members", e), { name: first }, { merge: true });
          const when = existing.invitedAt ? `You last sent an invite ${when_(existing.invitedAt)}.` : "You haven't sent an invite yet.";
          put(msg, h("b", {}, `${n || e} is already in ${groupName(S.group)}. `), when + " ", h("br"), inviteBtn(e, n, existing.invitedAt ? "Send it again" : "Send the invite email"));
        } else {
          await setDoc(doc(db, "members", e), { addedAt: serverTimestamp(), name: first, groups: [S.gid] });
          put(msg, `Added ${first || e}. `, h("br"), inviteBtn(e, first, "Send the invite email"));
        }
        email.value = ""; fname.value = "";
      } catch (x) { msg.textContent = niceError(x); }
    }
  }, "Add to the group");
  S.viewUnsubs.push(onSnapshot(query(collection(db, "members"), where("groups", "array-contains", S.gid)), snap => {
    current = {}; snap.docs.forEach(d => { current[d.id] = d.data(); });
    const rows = snap.docs.map(d => ({ e: d.id, n: d.data().name || "", inv: d.data().invitedAt })).sort((a, b) => (a.n || a.e).localeCompare(b.n || b.e));
    put(list, ...(rows.length ? rows.map(({ e, n, inv }) => h("div", { class: "cm-memrow" }, h("span", {}, n ? h("b", {}, n + " ") : null, h("small", {}, e), h("small", { class: inv ? "cm-invited" : "cm-notinvited" }, inv ? `Invited ${when_(inv)}` : "Not invited yet")), inviteBtn(e, n, inv ? "Resend" : "Invite", "cm-link"),
      h("button", { class: "cm-link", onclick: async () => {
        if (!confirm(`Remove ${n || e} from ${groupName(S.group)}? He won't be able to get into this group anymore.`)) return;
        try {
          const ref = doc(db, "members", e), d = await getDoc(ref);
          const left = ((d.exists() && d.data().groups) || []).filter(g => g !== S.gid);
          if (left.length) await updateDoc(ref, { groups: arrayRemove(S.gid) }); else await deleteDoc(ref);
        } catch (x) { toast(niceError(x)); }
      } }, "Remove"))) : [h("p", { class: "cm-empty" }, "No one added to this group yet.")]));
  }));
  const backup = h("button", {
    class: "cm-ghost", onclick: async () => {
      backup.disabled = true; backup.textContent = "Gathering…";
      try {
        const out = { exportedAt: new Date().toISOString(), group: groupName(S.group), profiles: {}, posts: [] };
        (await getDocs(gcol("profiles"))).forEach(d => { const { photo, ...rest } = d.data(); out.profiles[d.id] = rest; });
        for (const d of (await getDocs(gcol("posts"))).docs) {
          const p = { id: d.id, ...d.data(), comments: [] };
          (await getDocs(gcol("posts", d.id, "comments"))).forEach(c => p.comments.push({ id: c.id, ...c.data() }));
          out.posts.push(p);
        }
        const blob = new Blob([JSON.stringify(out, (k, v) => (v && v.toDate ? v.toDate().toISOString() : v), 2)], { type: "application/json" });
        const a = h("a", { href: URL.createObjectURL(blob), download: `cairn-${S.gid}-backup-${new Date().toISOString().slice(0, 10)}.json` });
        document.body.append(a); a.click(); a.remove();
      } catch (x) { toast(niceError(x)); }
      backup.disabled = false; backup.textContent = "Download a backup";
    }
  }, "Download a backup");
  const weeks = SPACES.filter(s => s.week);
  const setSurvey = async on => {
    try { await setDoc(gdoc(), { surveyOpen: on, updatedAt: serverTimestamp() }, { merge: true }); toast(on ? "Survey open ✓" : "Survey closed"); }
    catch (x) { toast(niceError(x)); }
  };
  const n = weekNow();
  const cur = weeks.find(w => w.week === n);
  const next = weeks.find(w => w.week === n + 1);
  const weekCard = h("div", { class: "cm-card flat" },
    h("h2", {}, "Weeks open to the group"),
    h("p", { class: "cm-small" }, "The guys can see every week in the menu. They can post in the ones you've opened, and see what's ahead in the rest."),
    h("p", { class: "cm-weeknow" }, S.surveyOpen ? h("span", {}, h("small", {}, "Open through"), "The finish", h("em", {}, "Add your stone")) : n ? h("span", {}, h("small", {}, "Open through"), `Week ${String(n).padStart(2, "0")}`, cur ? h("em", {}, cur.name) : null) : h("span", {}, h("small", {}, "Open through"), "Base Camp only")),
    h("div", { class: "cm-weekbtns" },
      next ? h("button", { class: "cm-btn sm", onclick: () => setOpen(n + 1) }, `Open Week ${String(n + 1).padStart(2, "0")}`)
        : S.surveyOpen ? h("span", { class: "cm-small" }, "Every week and the survey are open.")
        : h("button", { class: "cm-btn sm", onclick: () => setSurvey(true) }, "Open the survey"),
      S.surveyOpen ? h("button", { class: "cm-ghost", onclick: () => { if (confirm("Close the survey? The guys won't see it until you open it again.")) setSurvey(false); } }, "Close the survey")
        : n > 0 ? h("button", { class: "cm-ghost", onclick: () => { if (confirm(`Close Week ${String(n).padStart(2, "0")} again?`)) setOpen(n - 1); } }, "Step back a week") : null));

  // End-of-trail survey results (anonymous)
  const svBox = h("div", {}, h("p", { class: "cm-small" }, "Loading…"));
  const whoBox = h("div", { class: "cm-sv-who" });
  // Who's laid a stone. Names only, never linked to what anyone wrote.
  const loadWho = async () => {
    try {
      const done = new Set((await getDocs(gcol("surveyDone"))).docs.map(d => d.id));
      const men = Object.entries(S.profiles).filter(([u, p]) => u !== S.user.uid && !ADMINS.includes((p.email || "").toLowerCase()))
        .sort((a, b) => (a[1].name || "").localeCompare(b[1].name || ""));
      if (!men.length) { put(whoBox); return; }
      const laid = men.filter(([u]) => done.has(u)), not = men.filter(([u]) => !done.has(u));
      const chip = ([u, p], on) => h("span", { class: "cm-sv-chip" + (on ? " on" : "") }, on ? "● " : "○ ", p.name || "A member");
      put(whoBox,
        h("p", { class: "cm-sv-line" }, h("b", {}, `Laid (${laid.length}) `)), h("div", { class: "cm-sv-chips" }, ...laid.map(m => chip(m, true))),
        not.length ? h("p", { class: "cm-sv-line" }, h("b", {}, `Not yet (${not.length}) `)) : null,
        not.length ? h("div", { class: "cm-sv-chips" }, ...not.map(m => chip(m, false))) : null);
    } catch (x) { put(whoBox, h("p", { class: "cm-small" }, "Couldn't load who's in yet. If you just updated the site, paste the new Firestore rules.")); }
  };
  const tally = (rows, k) => rows.reduce((m, r) => { if (r[k]) m[r[k]] = (m[r[k]] || 0) + 1; return m; }, {});
  const avg = a => { const v = a.filter(n => n > 0); return v.length ? (v.reduce((x, y) => x + y, 0) / v.length).toFixed(1) : "–"; };
  const LBL = { long: "Too long", right: "About right", short: "Too short", small: "Too small", big: "Too big", yes: "Yes", maybe: "Maybe", no: "Not yet",
    round: "Another round", monthly: "Monthly drop-in", basecamp: "Base Camp is enough", none: "Not right now" };
  const line = (label, m) => h("p", { class: "cm-sv-line" }, h("b", {}, label + " "), Object.entries(m).map(([k, n]) => `${LBL[k] || k} ${n}`).join(" · ") || "–");
  const weekName = n => (SPACES.find(s => s.week === n) || {}).name || `Week ${n}`;
  const loadSurvey = async () => {
    try {
      const rows = (await getDocs(gcol("feedback"))).docs.map(d => ({ id: d.id, ...d.data() }));
      const men = (await getDocs(query(collection(db, "members"), where("groups", "array-contains", S.gid)))).docs.filter(d => !ADMINS.includes(d.id)).length;
      if (!rows.length) { put(svBox, h("p", { class: "cm-sv-big" }, h("b", {}, "0"), men ? ` of ${men} back` : " back", h("span", {}, "No stones laid yet."))); return; }
      const wk = k => { const m = {}; rows.forEach(r => (r[k] || []).forEach(n => { m[n] = (m[n] || 0) + 1; })); return Object.entries(m).sort((a, b) => b[1] - a[1]).map(([n, c]) => `${weekName(+n)} (${c})`).join(", ") || "–"; };
      const nx = {}; rows.forEach(r => (r.next || []).forEach(k => { nx[k] = (nx[k] || 0) + 1; }));
      const P = k => avg(rows.map(r => (r.parts || {})[k] ?? -1));
      const texts = [["got", "What they got"], ["worked", "What worked"], ["change", "What to change"], ["host", "How you could host better"], ["note", "Notes for the next men"]];
      put(svBox,
        h("p", { class: "cm-sv-big" }, h("b", {}, String(rows.length)), men ? ` of ${men} back` : (rows.length === 1 ? " response" : " responses"), h("span", {}, `Overall ${avg(rows.map(r => r.overall || 0))} of 5 stones`)),
        h("p", { class: "cm-sv-line" }, h("b", {}, "Gear "), `Gatherings ${P("gatherings")} · Workbook ${P("workbook")} · Weekly pages ${P("pages")} · Base Camp ${P("basecamp")}`),
        h("p", { class: "cm-sv-line" }, h("b", {}, "Stayed with them "), wk("stayed")),
        h("p", { class: "cm-sv-line" }, h("b", {}, "Didn't land "), wk("missed")),
        line("Ten weeks", tally(rows, "length")), line("Each gathering", tally(rows, "meeting")), line("Group size", tally(rows, "size")),
        line("Send a friend", tally(rows, "friend")), line("Next", nx),
        ...texts.map(([k, t]) => {
          const said = rows.filter(r => r[k]);
          return said.length ? h("details", { class: "cm-sv-texts" }, h("summary", {}, `${t} (${said.length})`),
            ...said.map(r => h("blockquote", {}, r[k], k === "note" ? h("small", {}, r.share ? "OK to share" : "Just for you") : null))) : null;
        }));
    } catch (x) { put(svBox, h("p", { class: "cm-err" }, niceError(x))); }
  };
  loadSurvey();
  loadWho();
  const nudge = async () => {
    if (!confirm("Send a reminder? Anyone who hasn't added his stone yet will see a note from you next time he opens Cairn.")) return;
    try { await setDoc(gdoc(), { nudgeAt: serverTimestamp() }, { merge: true }); toast("Reminder sent ✓"); }
    catch (x) { toast(niceError(x)); }
  };
  const REMIND = "Hey brother, if you haven't yet, take five minutes and add your stone. It's the survey in Cairn, under Spaces, and it's anonymous. It'll help the next group of men!! https://cairnmen.com/community/#s=survey";
  const copyText = h("button", { class: "cm-ghost", onclick: () => { (navigator.clipboard ? navigator.clipboard.writeText(REMIND) : Promise.reject()).then(() => toast("Copied. Paste it in the group chat ✓"), () => prompt("Copy this", REMIND)); } }, "Copy a text for the group chat");
  const surveyCard = h("div", { class: "cm-card flat" },
    h("h2", {}, "Add your stone"),
    h("p", { class: "cm-small" }, S.surveyOpen
      ? "The survey is open. You'll see who's laid a stone so you can nudge the rest, but answers stay anonymous. You never see who said what."
      : "The anonymous survey for the end of the ten weeks. Open it from the card above once the last week is open."),
    S.surveyOpen ? h("div", { class: "cm-weekbtns" }, h("button", { class: "cm-btn sm", onclick: nudge }, "Send a reminder"), copyText) : null,
    S.nudgeAt ? h("p", { class: "cm-small" }, `Last reminder ${when_({ toMillis: () => S.nudgeAt, toDate: () => new Date(S.nudgeAt) })}.`) : null,
    h("a", { class: "cm-small-link", href: "#s=survey" }, "Preview the survey →"),
    whoBox,
    svBox);
  // Groups: each one private. Start a new one, switch between them, mark one finished.
  const gname = h("input", { type: "text", maxlength: 40, placeholder: "Name it, like Spring 2027", autocomplete: "off" });
  const gmsg = h("p", { class: "cm-err", role: "status" });
  const startGroup = h("button", { class: "cm-btn sm", onclick: async () => {
    const name = gname.value.trim();
    if (!name) { gmsg.textContent = "Give the new group a name first."; return; }
    let id = name.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "").slice(0, 40) || "group";
    if (S.groups.some(g => g.id === id)) id += "-" + Date.now().toString(36).slice(-4);
    if (!confirm(`Start a new group called "${name}"? It begins as a blank slate, private to the men you add to it.`)) return;
    startGroup.disabled = true;
    try {
      await setDoc(doc(db, "groups", id), { name, createdAt: serverTimestamp(), openThrough: 1, surveyOpen: false });
      const g = { id, name, createdAt: { toMillis: () => Date.now() }, openThrough: 1 };
      S.groups.unshift(g);
      toast(`${name} is ready ✓`);
      await switchGroup(id);
    } catch (x) { gmsg.textContent = niceError(x); startGroup.disabled = false; }
  } }, "Start a new group");
  const groupStatus = g => g.finishedAt ? "Finished" : g.surveyOpen ? "At the finish" : `Open through Week ${String(g.openThrough || 1).padStart(2, "0")}`;
  const groupsCard = h("div", { class: "cm-card flat" },
    h("h2", {}, "Your groups"),
    h("p", { class: "cm-small" }, "Each group is completely private, with its own Base Camp, weeks, messages and survey. Men only ever see their own group. You can step into any of them."),
    h("div", { class: "cm-grouplist" }, S.groups.map(g => h("div", { class: "cm-grouprow" + (g.id === S.gid ? " on" : "") },
      h("span", {}, h("b", {}, groupName(g)), h("small", {}, groupStatus(g))),
      g.id === S.gid ? h("small", { class: "cm-here" }, "You're here") : h("button", { class: "cm-link", onclick: () => switchGroup(g.id) }, "Open")))),
    h("div", { class: "cm-addform" }, gname, startGroup), gmsg);
  const finish = async on => {
    if (on && !confirm(`Mark ${groupName(S.group)} as finished? Every week opens for good and the survey closes. Nobody loses access, ever. The men can keep posting, reading and messaging.`)) return;
    if (!on && !confirm(`Reopen ${groupName(S.group)}? Weeks go back to what you'd opened before.`)) return;
    try { await setDoc(gdoc(), { finishedAt: on ? serverTimestamp() : null, edition: on ? EDITION : null, surveyOpen: false, updatedAt: serverTimestamp() }, { merge: true }); toast(on ? "Marked finished ✓" : "Reopened"); }
    catch (x) { toast(niceError(x)); }
  };
  const finishCard = h("div", { class: "cm-card flat" },
    h("h2", {}, S.group.finishedAt ? "This group has finished" : "When the ten weeks wrap"),
    h("p", { class: "cm-small" }, S.group.finishedAt
      ? "Every week stays open and the men keep their access for life. They can sign in, read back through everything, post in Base Camp and message each other anytime. Their weeks, readings, books and workbook stay exactly as they were when they finished, even as you update things for future groups."
      : "Mark the group finished once you're done. Every week opens for good and the survey closes, but nobody loses access. The men keep everything for life, and their weeks, readings, books and workbook are saved just as they walked them."),
    S.group.finishedAt ? h("button", { class: "cm-ghost", onclick: () => finish(false) }, "Reopen the group") : h("button", { class: "cm-ghost", onclick: () => finish(true) }, "Mark finished"));
  shell("host", h("div", { class: "cm-main" },
    h("header", { class: "cm-space-head" }, h("p", { class: "eyebrow" }, "Only you see this"), h("h1", {}, "Host ", h("em", {}, "tools")),
      h("p", { class: "cm-lead" }, "You're looking at ", h("b", {}, groupName(S.group)), ". Everything below is for this group only.")),
    reportsCard(),
    liveSetupCard(),
    pulseCard(),
    groupsCard,
    S.group.finishedAt ? null : weekCard,
    h("div", { class: "cm-card flat" },
      h("h2", {}, "Who's in ", groupName(S.group)),
      h("p", { class: "cm-small" }, "Add his first name and the email he'll sign in with, then send the invite. It opens your email app with a welcome note to him, ready to send."),
      h("div", { class: "cm-addform" }, fname, email, add), msg, list),
    surveyCard,
    h("div", { class: "cm-card flat" },
      h("h2", {}, "Backup"),
      h("p", { class: "cm-small" }, "Saves every post, comment and profile to a file on your device. Direct messages stay private and aren't included."),
      backup),
    finishCard));
}

// Reports from the men. Only Jason sees these, and only here.
function reportsCard() {
  const box = h("div", { class: "cm-card flat cm-reports", "data-needs-reports": true, "data-needs-profiles": true });
  let showDone = false;
  const paint = () => {
    const open = S.reports.filter(r => !r.handled), done = S.reports.filter(r => r.handled);
    if (!S.reports.length) { box.hidden = true; return; }
    box.hidden = false;
    const row = r => h("div", { class: "cm-report" + (r.handled ? " done" : "") },
      h("small", {}, `${nameOf(r.by)} reported a ${r.kind || "post"} by ${nameOf(r.about)} · ${when_(r.createdAt)}`),
      h("blockquote", {}, r.text || ""),
      r.note ? h("p", {}, h("b", {}, "His note: "), r.note) : null,
      h("div", { class: "cm-row" },
        r.where ? h("a", { class: "cm-link", href: r.where }, "Go to it") : h("small", { class: "cm-small" }, "From a private message"),
        r.handled
          ? h("button", { class: "cm-link", onclick: () => deleteDoc(gdoc("reports", r.id)).catch(x => toast(niceError(x))) }, "Clear")
          : h("button", { class: "cm-btn sm", onclick: () => updateDoc(gdoc("reports", r.id), { handled: true }).catch(x => toast(niceError(x))) }, "Mark handled")));
    put(box,
      h("h2", {}, "Reports", open.length ? h("span", { class: "cm-badge" }, open.length) : null),
      h("p", { class: "cm-small" }, open.length ? "Only you can see these. Nothing has changed in the group." : "All caught up."),
      open.map(row),
      done.length ? h("button", { class: "cm-link", onclick: () => { showDone = !showDone; paint(); } }, showDone ? "Hide handled" : `Show handled (${done.length})`) : null,
      showDone ? done.map(row) : null);
  };
  box.addEventListener("reports", paint); box.addEventListener("profiles", paint); paint();
  return box;
}

// Give the tab row a solid full-width background only once it's pinned to the top
addEventListener("scroll", () => {
  const t = document.querySelector(".cm-tabs");
  if (t) t.classList.toggle("stuck", t.getBoundingClientRect().top <= 0.5 && scrollY > 0);
}, { passive: true });
