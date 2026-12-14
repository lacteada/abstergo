/* Mensajes y confirmaciones con SweetAlert2.

   - El éxito no interrumpe: se escribe en una línea dentro del contenido, con
     la hora, y desaparece solo. Silencio cuando todo va bien.
   - El error y la advertencia sí avisan con un toast: hay que verlos.
   - Los enlaces de baja ([data-eliminar]) piden confirmación y envían el POST.
   Si SweetAlert no carga, el enlace sigue funcionando como enlace normal.

   Los eventos van por delegación: las filas que reemplazan la búsqueda o el
   modal siguen funcionando sin volver a enganchar listeners.
   `window.Mensajes.avisar` lo reutiliza modal.js tras guardar.
*/
(function () {
  function iconoDe(nivel) {
    if (nivel.indexOf("error") !== -1) return "error";
    if (nivel.indexOf("warning") !== -1) return "warning";
    if (nivel.indexOf("success") !== -1) return "success";
    return "info";
  }

  // El éxito va en su lugar: una línea con la hora, sin modal ni toast.
  function enLinea(texto) {
    const principal = document.querySelector(".main");
    if (!principal) return false;
    let barra = principal.querySelector("[data-guardado]");
    if (!barra) {
      barra = document.createElement("p");
      barra.className = "guardado";
      barra.setAttribute("data-guardado", "");
      barra.setAttribute("role", "status");
      principal.prepend(barra);
    }
    const hora = new Date().toLocaleTimeString("es-CL", {
      hour: "2-digit",
      minute: "2-digit",
    });
    barra.textContent = texto + " · " + hora;
    clearTimeout(barra.temporizador);
    barra.temporizador = setTimeout(function () {
      barra.remove();
    }, 6000);
    return true;
  }

  function avisar(nivel, texto) {
    const tipo = String(nivel || "info");
    if (tipo.indexOf("success") !== -1 && enLinea(texto)) return;
    if (!window.Swal) return;
    Swal.fire({
      toast: true,
      position: "top-end",
      icon: iconoDe(tipo),
      title: texto,
      showConfirmButton: false,
      timer: 3200,
      timerProgressBar: true,
    });
  }

  window.Mensajes = { avisar: avisar };

  function avisos() {
    const contenedor = document.querySelector("[data-mensajes]");
    if (!contenedor) return;
    contenedor.querySelectorAll("[data-nivel]").forEach(function (nodo) {
      avisar(nodo.dataset.nivel, nodo.textContent.trim());
    });
  }

  // La dirección de la acción: el enlace la lleva en href y el botón en
  // data-url (acciones.js convierte los enlaces de fila en botones).
  function urlDe(elemento) {
    return elemento.getAttribute("href") || elemento.dataset.url || "";
  }

  function confirmaciones() {
    document.addEventListener("click", function (evento) {
      const enlaceBaja = evento.target.closest("[data-eliminar], a.accion.peligro");
      const enlaceDesactivar = evento.target.closest("[data-desactivar]");
      const enlaceReactivar = evento.target.closest("[data-reactivar]");
      const formulario = document.getElementById("form-baja");
      if (!formulario || !window.Swal) return; // sigue el enlace normal

      if (enlaceBaja) {
        evento.preventDefault();
        Swal.fire({
          icon: "warning",
          title: "¿Confirmas eliminar?",
          text: "Se borra del sistema y no se puede deshacer.",
          showCancelButton: true,
          confirmButtonText: "Eliminar",
          cancelButtonText: "Cancelar",
          confirmButtonColor: "#8B1D19",
          cancelButtonColor: "#5b6169",
        }).then(function (resultado) {
          if (resultado.isConfirmed) {
            formulario.action = urlDe(enlaceBaja);
            formulario.submit();
          }
        });
        return;
      }

      if (enlaceDesactivar) {
        evento.preventDefault();
        Swal.fire({
          icon: "warning",
          title: "¿Confirmas desactivar?",
          text: "Deja de estar disponible, pero se puede reactivar.",
          showCancelButton: true,
          confirmButtonText: "Desactivar",
          cancelButtonText: "Cancelar",
          confirmButtonColor: "#8a5a00",
          cancelButtonColor: "#5b6169",
        }).then(function (resultado) {
          if (resultado.isConfirmed) {
            formulario.action = urlDe(enlaceDesactivar);
            formulario.submit();
          }
        });
        return;
      }

      if (enlaceReactivar) {
        evento.preventDefault();
        Swal.fire({
          icon: "question",
          title: "¿Confirmas reactivar?",
          text: "El registro volverá a estar activo y disponible.",
          showCancelButton: true,
          confirmButtonText: "Reactivar",
          cancelButtonText: "Cancelar",
          confirmButtonColor: "#1d6b33",
          cancelButtonColor: "#5b6169",
        }).then(function (resultado) {
          if (resultado.isConfirmed) {
            formulario.action = urlDe(enlaceReactivar);
            formulario.submit();
          }
        });
      }
    });

    // Confirmación de formularios que lo piden (p. ej. "Enviar al tubo").
    document.addEventListener("submit", function (evento) {
      const formulario = evento.target.closest("form[data-confirmar]");
      if (!formulario || !window.Swal) return; // sin JS, envía el formulario
      if (formulario.dataset.confirmado === "1") {
        delete formulario.dataset.confirmado;
        return;
      }
      evento.preventDefault();
      Swal.fire({
        icon: "question",
        title: formulario.dataset.confirmar,
        showCancelButton: true,
        confirmButtonText: "Sí, continuar",
        cancelButtonText: "Cancelar",
        confirmButtonColor: "#C41230",
        cancelButtonColor: "#5b6169",
      }).then(function (resultado) {
        if (resultado.isConfirmed) {
          formulario.dataset.confirmado = "1";
          if (formulario.requestSubmit) {
            formulario.requestSubmit();
          } else {
            formulario.submit();
          }
        }
      });
    });
  }

  function iniciar() {
    avisos();
    confirmaciones();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", iniciar);
  } else {
    iniciar();
  }
})();
