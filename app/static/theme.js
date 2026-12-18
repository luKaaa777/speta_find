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

  // Festive colours: Halloween 20 Oct - 1 Nov, Christmas 1 Dec - 1 Jan, and Easter
  // (Orthodox, as kept in Romania) from Palm Sunday to Easter Monday.
  var now = new Date(), y = now.getFullYear(), md = (now.getMonth() + 1) * 100 + now.getDate();
  var a = y % 4, b = y % 7, d = (19 * (y % 19) + 15) % 30, e = (2 * a + 4 * b - d + 34) % 7;
  var easter = new Date(y, Math.floor((d + e + 114) / 31) - 1, (d + e + 114) % 31 + 1 + 13); // Julian + 13 days
  var fromEaster = Math.round((new Date(y, now.getMonth(), now.getDate()) - easter) / 864e5);
  var season = md >= 1201 || md <= 101 ? "christmas" : md >= 1020 && md <= 1101 ? "halloween"
    : fromEaster >= -7 && fromEaster <= 1 ? "easter" : "";
  if (season) document.documentElement.dataset.season = season;
})();
