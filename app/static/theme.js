// Runs in <head> so the saved theme applies before the page is drawn (no white flash).
// Until someone picks a theme, the computer's own light/dark setting is used.
(function () {
  try {
    var saved = localStorage.getItem("notary-finder.theme");
    var dark = saved ? saved === "dark" : window.matchMedia("(prefers-color-scheme: dark)").matches;
    document.documentElement.dataset.theme = dark ? "dark" : "light";
  } catch (e) {
    document.documentElement.dataset.theme = "light";
  }
})();
