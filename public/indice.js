// Las pestañas con el índice del convenio
const ORDINALES = ["primera", "segunda", "tercera", "cuarta", "quinta", "sexta", "séptima", "octava"];
const DISPOSICIONES = { preliminar: "DP", transitoria: "DT", adicional: "DA", final: "DF" };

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

const grupoDe = (numero) => {
  if (numero.startsWith("Artículo ")) {
    return "grupoArticulos";
  }
  if (numero.startsWith("Anexo")) {
    return "grupoSueldos";
  }
  return "grupoDisposiciones";
};

// "Anexo I, Área 3" pasa a "anexo-i-area-3", sin tildes para que el enlace se lea bien
const crearEnlace = (numero) => {
  const sinTildes = numero.toLowerCase().normalize("NFD").replace(/\p{Diacritic}/gu, "");
  const sinComas = sinTildes.replaceAll(",", "");
  return sinComas.replaceAll(" ", "-");
};

const abrirEnlace = () => {
  const enlace = location.hash.replace("#", "");
  const apartado = apartados.find((uno) => crearEnlace(uno.numero) === enlace);
  if (apartado) {
    nota.hidden = true;
    estado.textContent = "";
    mostrarApartado(apartado);
    apartadoTitulo.scrollIntoView({ block: "nearest" });
  }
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

  let grupoAnterior = "";
  for (const apartado of apartados) {
    const grupo = grupoDe(apartado.numero);
    if (grupo !== grupoAnterior) {
      const rotulo = document.createElement("p");
      rotulo.dataset.texto = grupo;
      rotulo.textContent = TEXTOS[idioma][grupo];
      pestanas.append(rotulo);
      grupoAnterior = grupo;
    }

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
  abrirEnlace();
};
