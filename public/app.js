const formulario = document.getElementById("formulario");
const campo = document.getElementById("pregunta");
const botonEnviar = document.getElementById("enviar");
const estado = document.getElementById("estado");
const nota = document.getElementById("nota");
const respuesta = document.getElementById("respuesta");
const listaCitas = document.getElementById("citas");
const portada = document.getElementById("portada");
const vistaApartado = document.getElementById("apartado");
const apartadoTitulo = document.getElementById("apartado-titulo");
const apartadoTexto = document.getElementById("apartado-texto");
const pestanas = document.getElementById("pestanas");
const selectorIdioma = document.getElementById("idioma");
const botonTema = document.getElementById("tema");

let idioma = localStorage.getItem("idioma") || "es";
let apartados = [];

const convenioCargado = cargarConvenio();

const preguntar = async (evento) => {
  evento.preventDefault();
  botonEnviar.disabled = true;
  nota.hidden = true;
  estado.textContent = TEXTOS[idioma].buscando;

  try {
    await convenioCargado;
    const contestacion = await fetch("/api/preguntar", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pregunta: campo.value, idioma: idioma }),
    });

    if (contestacion.status === 429) {
      estado.textContent = TEXTOS[idioma].limite;
    } else if (!contestacion.ok) {
      estado.textContent = TEXTOS[idioma].error;
    } else {
      const datos = await contestacion.json();
      estado.textContent = "";
      mostrarRespuesta(datos);
    }
  } catch {
    estado.textContent = TEXTOS[idioma].error;
  }

  botonEnviar.disabled = false;
};

const pintarBotonTema = () => {
  if (document.documentElement.dataset.tema === "oscuro") {
    botonTema.textContent = TEXTOS[idioma].modoClaro;
  } else {
    botonTema.textContent = TEXTOS[idioma].modoOscuro;
  }
};

const pintarTextos = () => {
  document.documentElement.lang = idioma;
  selectorIdioma.setAttribute("aria-label", TEXTOS[idioma].idioma);
  pestanas.setAttribute("aria-label", TEXTOS[idioma].indice);

  for (const elemento of document.querySelectorAll("[data-texto]")) {
    elemento.textContent = TEXTOS[idioma][elemento.dataset.texto];
  }
  pintarBotonTema();
};

formulario.addEventListener("submit", preguntar);
window.addEventListener("hashchange", abrirEnlace);

for (const boton of document.querySelectorAll("#ejemplos button")) {
  boton.addEventListener("click", () => {
    campo.value = boton.textContent;
    formulario.requestSubmit();
  });
}

botonTema.addEventListener("click", () => {
  let nuevo = "oscuro";
  if (document.documentElement.dataset.tema === "oscuro") {
    nuevo = "claro";
  }
  document.documentElement.dataset.tema = nuevo;
  localStorage.setItem("tema", nuevo);
  pintarBotonTema();
});

selectorIdioma.addEventListener("change", () => {
  idioma = selectorIdioma.value;
  localStorage.setItem("idioma", idioma);

  // La respuesta que haya en pantalla está en el idioma anterior, así que se quita
  nota.hidden = true;
  estado.textContent = "";
  vistaApartado.hidden = true;
  portada.hidden = false;
  history.replaceState(null, "", location.pathname);
  for (const boton of pestanas.querySelectorAll("button")) {
    boton.setAttribute("aria-current", "false");
  }
  pintarTextos();
});

selectorIdioma.value = idioma;
pintarTextos();
