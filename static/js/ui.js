/* Componentes de interfaz que necesitan comportamiento.
   Silencio cuando funciona: no hay aviso flotante, solo el cambio en el botón. */
(() => {
  document.addEventListener("click", async (evento) => {
    const boton = evento.target.closest("[data-copiar]");
    if (!boton) return;

    const texto = boton.dataset.copiar;
    try {
      await navigator.clipboard.writeText(texto);
      const original = boton.textContent;
      boton.textContent = "Copiado";
      setTimeout(() => { boton.textContent = original; }, 1200);
    } catch {
      /* Sin permiso de portapapeles no se interrumpe la tarea. */
    }
  });

  /* Capa de teclado: «/» busca, «?» muestra los atajos, Esc cierra el diálogo
     (lo hace el <dialog> nativo) y Tab sigue el orden visual. Nunca se
     intercepta mientras se escribe en un campo. */
  const esCampo = (elemento) =>
    Boolean(elemento) &&
    elemento.matches("input, textarea, select, [contenteditable='true']");

  const atajos = document.getElementById("atajos");

  document.addEventListener("keydown", (evento) => {
    if (evento.metaKey || evento.ctrlKey || evento.altKey) return;
    if (esCampo(document.activeElement)) return;

    if (evento.key === "/") {
      const buscador =
        document.querySelector("[data-busqueda]") ||
        document.querySelector("input[type='search']");
      if (!buscador) return;
      evento.preventDefault();
      buscador.focus();
      buscador.select();
      return;
    }

    if (evento.key === "?" && atajos && !atajos.open) {
      evento.preventDefault();
      atajos.showModal();
    }
  });

  document.addEventListener("click", (evento) => {
    if (evento.target.closest("[data-atajos-cerrar]") && atajos) {
      atajos.close();
    }
  });
})();

