// Apply the saved theme before first paint (shared key with the KE Workbench).
(function () {
  var t = null;
  try { t = localStorage.getItem('ke-theme'); } catch (e) {}
  if (t !== 'light' && t !== 'dark') {
    try { t = matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'; } catch (e) { t = 'light'; }
  }
  document.documentElement.setAttribute('data-theme', t);
  window.KE_SHELL = true;
})();
