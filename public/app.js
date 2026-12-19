const formulario = document.getElementById("formulario");
const campo = document.getElementById("pregunta");
const botonEnviar = document.getElementById("enviar");
const estado = document.getElementById("estado");
const resultado = document.getElementById("resultado");
const respuesta = document.getElementById("respuesta");
const listaCitas = document.getElementById("citas");
const articuloTitulo = document.getElementById("articulo-titulo");
const articuloTexto = document.getElementById("articulo-texto");
const selectorIdioma = document.getElementById("idioma");
const botonTema = document.getElementById("tema");
const articuloInicial = articuloTexto.innerHTML;

let idioma = localStorage.getItem("idioma") || "es";

const mostrarArticulo = (cita) => {
  const inicio = cita.articulo.indexOf(cita.texto);
  const antes = cita.articulo.slice(0, inicio);
  const despues = cita.articulo.slice(inicio + cita.texto.length);

  const marca = document.createElement("mark");
  marca.textContent = cita.texto;

  delete articuloTitulo.dataset.texto;
  articuloTitulo.textContent = cita.titulo;
  articuloTexto.replaceChildren(antes, marca, despues);
  marca.scrollIntoView({ block: "nearest" });
};

const crearCita = (cita) => {
  const numero = document.createElement("strong");
  numero.textContent = cita.numero;

  const boton = document.createElement("button");
  boton.type = "button";
  boton.append(numero, "«" + cita.texto + "»");
  boton.addEventListener("click", () => {
    for (const otro of listaCitas.querySelectorAll("button")) {
      otro.setAttribute("aria-pressed", "false");
    }
    boton.setAttribute("aria-pressed", "true");
    mostrarArticulo(cita);
  });

  const elemento = document.createElement("li");
  elemento.append(boton);
  return elemento;
};

const mostrarRespuesta = (datos) => {
  if (!datos.encontrada) {
    estado.textContent = TEXTOS[idioma].noLoSe;
    return;
  }

  respuesta.textContent = datos.respuesta;
  listaCitas.replaceChildren();
  for (const cita of datos.citas) {
    listaCitas.append(crearCita(cita));
  }
  resultado.hidden = false;
  listaCitas.querySelector("button").click();
};

const preguntar = async (evento) => {
  evento.preventDefault();
  botonEnviar.disabled = true;
  resultado.hidden = true;
  estado.textContent = TEXTOS[idioma].buscando;

  try {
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

formulario.addEventListener("submit", preguntar);

for (const boton of document.querySelectorAll("#ejemplos button")) {
  boton.addEventListener("click", () => {
    campo.value = boton.textContent;
    formulario.requestSubmit();
  });
}

const pintarBotonTema = () => {
  if (document.documentElement.dataset.tema === "oscuro") {
    botonTema.textContent = TEXTOS[idioma].modoClaro;
  } else {
    botonTema.textContent = TEXTOS[idioma].modoOscuro;
  }
};

botonTema.addEventListener("click", () => {
  let nuevo = "oscuro";
  if (document.documentElement.dataset.tema === "oscuro") {
    nuevo = "claro";
  }
  document.documentElement.dataset.tema = nuevo;
  localStorage.setItem("tema", nuevo);
  pintarBotonTema();
});

const pintarTextos = () => {
  document.documentElement.lang = idioma;
  document.title = TEXTOS[idioma].titulo;
  selectorIdioma.setAttribute("aria-label", TEXTOS[idioma].idioma);

  for (const elemento of document.querySelectorAll("[data-texto]")) {
    elemento.textContent = TEXTOS[idioma][elemento.dataset.texto];
  }
  pintarBotonTema();
};

selectorIdioma.addEventListener("change", () => {
  idioma = selectorIdioma.value;
  localStorage.setItem("idioma", idioma);

  // La respuesta que haya en pantalla está en el idioma anterior, así que se quita
  resultado.hidden = true;
  estado.textContent = "";
  articuloTitulo.dataset.texto = "textoConvenio";
  articuloTexto.innerHTML = articuloInicial;
  pintarTextos();
});

selectorIdioma.value = idioma;
pintarTextos();
