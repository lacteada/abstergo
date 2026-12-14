/* Días del período: se calculan con las fechas y no se editan a mano.

   El formulario también se abre dentro del modal, que reemplaza su contenido;
   por eso se reengancha con un MutationObserver y el script va global.
*/
(function () {
  function calcular(inicio, termino, dias) {
    if (!inicio.value || !termino.value) return;
    const desde = new Date(inicio.value + "T00:00:00");
    const hasta = new Date(termino.value + "T00:00:00");
    const total = Math.round((hasta - desde) / 86400000) + 1;
    dias.value = total > 0 ? total : "";
  }

  function enganchar(raiz) {
    const inicio = raiz.querySelector("#id_inicio");
    const termino = raiz.querySelector("#id_termino");
    const dias = raiz.querySelector("#id_dias");
    if (!inicio || !termino || !dias || dias.dataset.calculado === "1") return;
    dias.dataset.calculado = "1";
    const actualizar = function () {
      calcular(inicio, termino, dias);
    };
    inicio.addEventListener("change", actualizar);
    termino.addEventListener("change", actualizar);
    actualizar();
  }

  function iniciar() {
    enganchar(document);
    const dialogo = document.querySelector("[data-modal-dialog]");
    if (dialogo && window.MutationObserver) {
      new MutationObserver(function () {
        enganchar(dialogo);
      }).observe(dialogo, { childList: true });
    }
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", iniciar);
  } else {
    iniciar();
  }
})();
