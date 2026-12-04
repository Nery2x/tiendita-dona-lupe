// Preferencias de lectura (modo oscuro y letra grande), guardadas en el navegador
(function () {
  var r = document.documentElement;
  function leer(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function guardar(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  if (leer("tema") === "oscuro") r.setAttribute("data-tema", "oscuro");
  if (leer("letra") === "grande") r.setAttribute("data-letra", "grande");
  document.addEventListener("click", function (e) {
    var b = e.target.closest("[data-alternar]");
    if (!b) return;
    var k = b.getAttribute("data-alternar"), v = k === "tema" ? "oscuro" : "grande";
    var on = r.getAttribute("data-" + k) === v;
    if (on) r.removeAttribute("data-" + k); else r.setAttribute("data-" + k, v);
    guardar(k, on ? "" : v);
  });
  // Confirmación antes de acciones delicadas
  document.addEventListener("submit", function (e) {
    var m = e.target.getAttribute("data-confirmar");
    if (m && !window.confirm(m)) e.preventDefault();
  });
})();
