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

const ORDINALES = ["primera", "segunda", "tercera", "cuarta", "quinta", "sexta", "séptima", "octava"];
const DISPOSICIONES = { preliminar: "DP", transitoria: "DT", adicional: "DA", final: "DF" };

let idioma = localStorage.getItem("idioma") || "es";
let apartados = [];

// Lo que cabe en una pestaña: "22", "DA4", "€3"
const etiquetaCorta = (numero) => {
  if (numero.startsWith("Artículo ")) {
    return numero.replace("Artículo ", "");
  }
  if (numero.startsWith("Anexo I, Área ")) {
    return "€" + numero.replace("Anexo I, Área ", "");
  }
  if (numero.startsWith("Anexo")) {
    return "€T";
  }
  const partes = numero.split(" ");
  return DISPOSICIONES[partes[1]] + (ORDINALES.indexOf(partes[2]) + 1);
};

const crearFila = (tipo, valores) => {
  const fila = document.createElement("tr");
  for (const valor of valores) {
    const celda = document.createElement(tipo);
    celda.textContent = valor;
    fila.append(celda);
  }
  return fila;
};

const pintarTabla = (filas, cita) => {
  const textos = TEXTOS[idioma];
  const tabla = document.createElement("table");
  tabla.append(crearFila("th", [textos.puesto, textos.total2026, textos.base, textos.plus, textos.total2027]));

  for (const fila of filas) {
    const elemento = crearFila("td", [fila.puesto, fila.total_2026, fila.base_2026, fila.plus_2026, fila.total_2027]);
    if (cita && (fila.linea.includes(cita) || cita.includes(fila.linea))) {
      elemento.className = "citada";
    }
    tabla.append(elemento);
  }

  const contenedor = document.createElement("div");
  contenedor.className = "tabla";
  contenedor.append(tabla);
  apartadoTexto.replaceChildren(contenedor);
};

const pintarTexto = (texto, cita) => {
  if (!cita) {
    apartadoTexto.replaceChildren(texto);
    return;
  }
  const inicio = texto.indexOf(cita);
  const marca = document.createElement("mark");
  marca.textContent = cita;
  apartadoTexto.replaceChildren(texto.slice(0, inicio), marca, texto.slice(inicio + cita.length));
};

const mostrarApartado = (apartado, cita) => {
  portada.hidden = true;
  vistaApartado.hidden = false;
  apartadoTitulo.textContent = apartado.titulo;

  if (apartado.filas) {
    pintarTabla(apartado.filas, cita);
  } else {
    pintarTexto(apartado.texto, cita);
  }

  for (const boton of pestanas.children) {
    boton.setAttribute("aria-current", boton.dataset.id === String(apartado.id));
  }
  const actual = pestanas.querySelector('[aria-current="true"]');
  pestanas.scrollTop = actual.offsetTop - pestanas.offsetTop - pestanas.clientHeight / 2;
};

// En pantallas anchas la nota baja hasta la altura de la frase subrayada
const colocarNota = () => {
  nota.style.marginTop = "0";
  nota.classList.remove("unida");

  const marca = apartadoTexto.querySelector("mark, tr.citada");
  const esAncha = window.matchMedia("(min-width: 801px)").matches;
  if (nota.hidden || !marca || !esAncha) {
    return;
  }

  const distancia = marca.getBoundingClientRect().top - nota.getBoundingClientRect().top;
  if (distancia > 0) {
    nota.style.marginTop = distancia + "px";
    nota.classList.add("unida");
  }
};

const crearCita = (cita) => {
  const boton = document.createElement("button");
  boton.type = "button";
  boton.textContent = cita.numero + ": «" + cita.texto + "»";
  boton.addEventListener("click", () => {
    for (const otro of listaCitas.querySelectorAll("button")) {
      otro.setAttribute("aria-pressed", "false");
    }
    boton.setAttribute("aria-pressed", "true");
    const apartado = apartados.find((uno) => uno.id === cita.id);
    mostrarApartado(apartado, cita.texto);
    colocarNota();
    apartadoTexto.querySelector("mark, tr.citada")?.scrollIntoView({ block: "nearest" });
  });

  const elemento = document.createElement("li");
  elemento.append(boton);
  return elemento;
};

const mostrarRespuesta = (datos) => {
  if (!datos.encontrada) {
    estado.textContent = TEXTOS[idioma].noLoPone;
    return;
  }

  respuesta.textContent = datos.respuesta;
  listaCitas.replaceChildren();
  for (const cita of datos.citas) {
    listaCitas.append(crearCita(cita));
  }
  nota.hidden = false;
  listaCitas.querySelector("button").click();
};

const cargarConvenio = async () => {
  try {
    const contestacion = await fetch("/api/convenio");
    if (!contestacion.ok) {
      estado.textContent = TEXTOS[idioma].error;
      return;
    }
    apartados = await contestacion.json();
  } catch {
    estado.textContent = TEXTOS[idioma].error;
    return;
  }

  for (const apartado of apartados) {
    const boton = document.createElement("button");
    boton.type = "button";
    boton.dataset.id = apartado.id;
    boton.textContent = etiquetaCorta(apartado.numero);
    boton.title = apartado.titulo;
    boton.setAttribute("aria-label", apartado.titulo);
    boton.addEventListener("click", () => {
      nota.hidden = true;
      estado.textContent = "";
      mostrarApartado(apartado);
    });
    pestanas.append(boton);
  }
};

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
window.addEventListener("resize", colocarNota);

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
  for (const boton of pestanas.children) {
    boton.setAttribute("aria-current", "false");
  }
  pintarTextos();
});

selectorIdioma.value = idioma;
pintarTextos();
