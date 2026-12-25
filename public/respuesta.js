// El apartado abierto y la respuesta con sus citas
const crearFila = (tipo, valores) => {
  const fila = document.createElement("tr");
  for (const valor of valores) {
    const celda = document.createElement(tipo);
    celda.textContent = valor;
    if (tipo === "th") {
      celda.scope = "col";
    }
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
  // En móvil la tabla se desplaza de lado y sin esto no se puede con el teclado
  contenedor.tabIndex = 0;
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
  history.replaceState(null, "", "#" + crearEnlace(apartado.numero));

  if (apartado.filas) {
    pintarTabla(apartado.filas, cita);
  } else {
    pintarTexto(apartado.texto, cita);
  }

  for (const boton of pestanas.querySelectorAll("button")) {
    boton.setAttribute("aria-current", boton.dataset.id === String(apartado.id));
  }
  const actual = pestanas.querySelector('[aria-current="true"]');
  pestanas.scrollTop = actual.offsetTop - pestanas.offsetTop - pestanas.clientHeight / 2;
};

const copiarCita = async (boton, cita) => {
  const enlace = location.origin + "/#" + crearEnlace(cita.numero);
  const texto = cita.numero + ": «" + cita.texto + "»\n" + enlace;
  try {
    await navigator.clipboard.writeText(texto);
    boton.textContent = TEXTOS[idioma].copiada;
  } catch {
    boton.textContent = TEXTOS[idioma].noCopiada;
  }
};

const crearCita = (cita) => {
  const boton = document.createElement("button");
  boton.type = "button";
  boton.className = "frase";
  boton.textContent = cita.numero + ": «" + cita.texto + "»";
  boton.addEventListener("click", () => {
    for (const otro of listaCitas.querySelectorAll("button.frase")) {
      otro.setAttribute("aria-pressed", "false");
    }
    boton.setAttribute("aria-pressed", "true");
    const apartado = apartados.find((uno) => uno.id === cita.id);
    mostrarApartado(apartado, cita.texto);
    apartadoTexto.querySelector("mark, tr.citada")?.scrollIntoView({ block: "nearest" });
  });

  const elemento = document.createElement("li");
  const copiar = document.createElement("button");
  copiar.type = "button";
  copiar.className = "copiar";
  copiar.textContent = TEXTOS[idioma].copiar;
  copiar.addEventListener("click", () => copiarCita(copiar, cita));

  elemento.append(boton, copiar);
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
  listaCitas.querySelector("button.frase").click();
};
