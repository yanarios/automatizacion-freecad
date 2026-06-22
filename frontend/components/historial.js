export async function renderHistorial(panel) {
    panel.innerHTML = `
        <h2 class="panel__titulo">Historial</h2>
        <p class="panel__subtitulo">ÚLTIMOS 50 CÁLCULOS REALIZADOS</p>
        <div id="lista-historial">
            <p class="resultados__placeholder"><span class="loader"></span> Cargando...</p>
        </div>`;

    try {
        const res  = await fetch("http://localhost:5000/api/historial");
        const data = await res.json();
        const lista = document.getElementById("lista-historial");

        if (data.length === 0) {
            lista.innerHTML = `<p class="resultados__placeholder">No hay cálculos guardados aún.</p>`;
            return;
        }

        lista.innerHTML = data.map(r => `
    <div class="historial-card" data-id="${r.id}" data-componente="${r.componente}">
        <div class="historial-card__header">
            <span class="historial-componente">${r.componente.toUpperCase()}</span>
            <span class="historial-fecha">${r.fecha}</span>
        </div>
        <div class="historial-card__body">
            ${Object.entries(r.parametros).map(([k, v]) => `
                <span class="historial-param">${k.replace(/_/g, " ")}: <strong>${v}</strong></span>
            `).join("")}
        </div>
    </div>
`).join("");

// Evento click en cada card
lista.querySelectorAll(".historial-card").forEach(card => {
    card.addEventListener("click", () => {
        const registro = data.find(r => r.id === parseInt(card.dataset.id));
        if (!registro) return;

        const resultados = document.getElementById("resultados");
        let html = `<div class="badge badge--success">✓ CÁLCULO RECUPERADO</div>`;

        for (const [seccion, valores] of Object.entries(registro.resultados)) {
            if (seccion === "status" || seccion === "archivo_step") continue;
            if (typeof valores !== "object") continue;

            html += `
            <p class="resultados__titulo">${seccion.replace(/_/g, " ").toUpperCase()}</p>
            <div class="resultado-card">
                ${Object.entries(valores).map(([k, v]) => `
                    <div class="resultado-fila">
                        <span class="resultado-fila__key">${k.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase())}</span>
                        <span class="resultado-fila__val">${v}</span>
                    </div>`).join("")}
            </div>`;
        }

        resultados.style.opacity = "0";
        resultados.innerHTML = html;
        resultados.style.transition = "opacity 0.25s ease";
        requestAnimationFrame(() => { resultados.style.opacity = "1"; });
    });
});

    } catch {
        document.getElementById("lista-historial").innerHTML =
            `<div class="panel-error">No se pudo cargar el historial.</div>`;
    }
}