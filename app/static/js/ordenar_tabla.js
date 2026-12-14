document.addEventListener("DOMContentLoaded", function () {
    const tabla = document.querySelector(".tabla-financiera");
    if (!tabla) return;

    const cuerpo = tabla.querySelector("tbody");
    const botones = tabla.querySelectorAll(".sort-btn");
    if (!cuerpo || botones.length === 0) return;

    let columnaActual = "fecha";
    let direccionActual = "desc";

    const columnas = {
        fecha: 0,
        descripcion: 1,
        categoria: 2,
        monto: 3
    };

    function ordenar(columna, direccion) {
        const filas = Array.from(cuerpo.querySelectorAll("tr"));

        filas.sort((filaA, filaB) => {
            const indice = columnas[columna];
            const celdaA = filaA.querySelectorAll("td")[indice];
            const celdaB = filaB.querySelectorAll("td")[indice];

            const valorA = celdaA.dataset.sortValue;
            const valorB = celdaB.dataset.sortValue;
            let comparacion;

            if (columna === "fecha") {
                comparacion = valorA.localeCompare(valorB);
            } else if (columna === "monto") {
                comparacion = Number(valorA) - Number(valorB);
            } else {
                comparacion = valorA.localeCompare(valorB, "es", { sensitivity: "base" });
            }

            return direccion === "asc" ? comparacion : -comparacion;
        });

        filas.forEach(fila => cuerpo.appendChild(fila));
    }

    function actualizarIconos() {
        botones.forEach(boton => {
            const icono = boton.querySelector("i");
            if (boton.dataset.sort === columnaActual) {
                icono.className = direccionActual === "asc"
                    ? "bi bi-arrow-up"
                    : "bi bi-arrow-down";
            } else {
                icono.className = "bi bi-arrow-down-up";
            }
        });
    }

    botones.forEach(boton => {
        boton.addEventListener("click", function () {
            const columna = this.dataset.sort;
            if (columna === columnaActual) {
                direccionActual = direccionActual === "asc" ? "desc" : "asc";
            } else {
                columnaActual = columna;
                direccionActual = "asc";
            }
            ordenar(columnaActual, direccionActual);
            actualizarIconos();
        });
    });

    ordenar(columnaActual, direccionActual);
    actualizarIconos();
});