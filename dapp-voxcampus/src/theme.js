// Mode terang / gelap. Pilihan disimpan di localStorage (opsional: bila diblokir, tetap berfungsi).
const KEY = "voxcampus-tema";

function tema() {
  try {
    const t = localStorage.getItem(KEY);
    if (t === "light" || t === "dark") return t;
  } catch { /* storage diblokir */ }
  return window.matchMedia?.("(prefers-color-scheme: dark)").matches ? "dark" : "light";
}

function terapkan(t) {
  document.documentElement.dataset.theme = t;
  const btn = document.getElementById("themeBtn");
  if (btn) {
    btn.setAttribute("aria-label", t === "dark" ? "Ganti ke mode terang" : "Ganti ke mode gelap");
    btn.setAttribute("aria-pressed", String(t === "dark"));
  }
}

terapkan(tema());
document.getElementById("themeBtn")?.addEventListener("click", () => {
  const baru = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
  terapkan(baru);
  try { localStorage.setItem(KEY, baru); } catch { /* abaikan */ }
});
