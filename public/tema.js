// Va en el <head> para que la página no parpadee en claro antes de ponerse oscura
const temaGuardado = localStorage.getItem("tema");
const prefiereOscuro = window.matchMedia("(prefers-color-scheme: dark)").matches;

if (temaGuardado === "oscuro" || (temaGuardado === null && prefiereOscuro)) {
  document.documentElement.dataset.tema = "oscuro";
} else {
  document.documentElement.dataset.tema = "claro";
}
