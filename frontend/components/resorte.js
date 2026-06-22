const TIPOS_EXTREMO = [
    { valor: "escuadrado_rectificado", etiqueta: "Escuadrado y rectificado (más común)" },
    { valor: "escuadrado",             etiqueta: "Escuadrado sin rectificar" },
    { valor: "abierto",                etiqueta: "Extremo abierto (sin tratar)" },
    { valor: "cerrado",                etiqueta: "Cerrado sin rectificar" },
];

export async function renderResorte(panel) {
    let materiales = [];
    try {
        const res = await fetch("http://localhost:5000/api/materiales/resorte");
        materiales = await res.json();
    } catch {
        materiales = [];
    }

    panel.innerHTML = `
        <h2 class="panel__titulo">Resorte Helicoidal</h2>
        <p class="panel__subtitulo">COMPRESIÓN · FACTOR DE WAHL · C = 8 · FS = 1.5</p>

        <form id="form-resorte" novalidate autocomplete="off">

            <p class="form__seccion">01 — CONDICIONES DE CARGA</p>

            <div class="campo-grupo">
                <label for="fuerza_max_n">Fuerza máxima</label>
                <div class="input-wrapper">
                    <input type="number" id="fuerza_max_n" name="fuerza_max_n"
                        placeholder="ej: 500" min="0.1" step="0.1" required>
                    <span class="input-unidad">N</span>
                </div>
                <span class="campo-hint">Carga máxima que debe soportar el resorte comprimido.</span>
            </div>

            <div class="campo-grupo">
                <label for="deflexion_mm">Deflexión requerida</label>
                <div class="input-wrapper">
                    <input type="number" id="deflexion_mm" name="deflexion_mm"
                        placeholder="ej: 30" min="1" step="0.5" required>
                    <span class="input-unidad">mm</span>
                </div>
                <span class="campo-hint">Compresión total bajo la fuerza máxima aplicada.</span>
            </div>

            <p class="form__seccion">02 — CONFIGURACIÓN</p>

            <div class="campo-grupo">
                <label for="tipo_extremo">Tipo de extremo</label>
                <select id="tipo_extremo" name="tipo_extremo">
                    ${TIPOS_EXTREMO.map(t =>
                        `<option value="${t.valor}">${t.etiqueta}</option>`
                    ).join("")}
                </select>
                <span class="campo-hint">Determina la cantidad de espiras muertas de apoyo.</span>
            </div>

            <p class="form__seccion">03 — MATERIAL</p>

            <div class="campo-grupo">
                <label for="material-resorte">Material del alambre</label>
                <select id="material-resorte">
                    ${materiales.map(m =>
                        `<option value="${m.sy_mpa}" data-id="${m.id}">${m.nombre} — Sy ${m.sy_mpa} MPa</option>`
                    ).join("")}
                    <option value="">Personalizado</option>
                </select>
            </div>

            <div class="campo-grupo">
                <label for="sy_mpa">Resistencia a la fluencia (Sy)</label>
                <div class="input-wrapper">
                    <input type="number" id="sy_mpa" name="sy_mpa"
                        placeholder="ej: 800" min="1" step="1" required>
                    <span class="input-unidad">MPa</span>
                </div>
                <span class="campo-hint">Se autocompleta al seleccionar material. Editá para personalizar.</span>
            </div>

            <div class="info-box">
                <p class="info-box__titulo">REFERENCIA · ÍNDICE DEL RESORTE</p>
                <div class="info-box__fila">
                    <span>C = 4 – 6</span><span>Resorte rígido, alambre grueso</span>
                </div>
                <div class="info-box__fila info-box__fila--activo">
                    <span>C = 8</span><span>Valor usado en este cálculo (óptimo)</span>
                </div>
                <div class="info-box__fila">
                    <span>C = 10 – 12</span><span>Resorte flexible, alambre fino</span>
                </div>
            </div>

            <div id="error-resorte" class="panel-error" style="display:none;"></div>
            <button type="submit" class="btn-calcular">CALCULAR RESORTE</button>

        </form>`;

    const selector = panel.querySelector("#material-resorte");
    const inputSy  = panel.querySelector("#sy_mpa");

    if (materiales.length > 0) inputSy.value = materiales[0].sy_mpa;

    selector.addEventListener("change", () => {
    if (selector.value !== "") {
        inputSy.value = selector.value;
        inputSy.dispatchEvent(new Event("input"));
        inputSy.closest(".campo-grupo").querySelector(".campo-hint").textContent =
            "Se autocompleta al seleccionar material. Editá para personalizar.";
    } else {
        inputSy.value = "";
        inputSy.classList.remove("input--ok");
        inputSy.classList.add("input--error");
        inputSy.closest(".campo-grupo").querySelector(".campo-hint").textContent =
            "⚠ Ingresá manualmente el Sy del material en MPa.";
        inputSy.focus();
    }
});

    panel.querySelectorAll("input[required]").forEach(input => {
        input.addEventListener("input", () => validarCampo(input));
        input.addEventListener("blur",  () => validarCampo(input));
    });
}

function validarCampo(input) {
    const val = parseFloat(input.value);
    const min = parseFloat(input.min);
    if (input.value === "" || isNaN(val) || val < min) {
        input.classList.add("input--error");
        input.classList.remove("input--ok");
        return false;
    }
    input.classList.remove("input--error");
    input.classList.add("input--ok");
    return true;
}