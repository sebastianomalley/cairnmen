// Cairn's Firebase project. These settings are public by design.
// What keeps the community private is firestore.rules, not this file.
export const firebaseConfig = {
  apiKey: "AIzaSyBGhFbEGPbE5-AlF4HrgjhTjqmwFyBtbbA",
  authDomain: "cairn-8a7bf.firebaseapp.com",
  projectId: "cairn-8a7bf",
  storageBucket: "cairn-8a7bf.firebasestorage.app",
  messagingSenderId: "944324115301",
  appId: "1:944324115301:web:2f269e3a42dc703c393f8c"
};

// Hosts. Must match the list in firestore.rules.
export const ADMINS = ["sebastianomalley@gmail.com"];

// Designed invite emails, sent from Jason's Gmail through EmailJS (free plan).
// Leave blank to fall back to opening the email app.
export const EMAILJS = { publicKey: "Do89pyAlWnn5e59WD", serviceId: "service_kht9qnr", templateId: "template_wvuls8f" };
