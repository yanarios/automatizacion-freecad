export async function renderChaveta(panel) {
    let materiales = [];
    try {
        const res = await fetch("http://localhost:5000/api/materiales/chaveta");
        materiales = await res.json();
    } catch {
        materiales = [];
    }

    panel.innerHTML = `
        <h2 class="panel__titulo">Chaveta Prismática</h2>
        <p class="panel__subtitulo">SELECCIÓN DIN 6885 · CRITERIO CORTE Y APLASTAMIENTO · FS = 2.0</p>

        <form id="form-chaveta" novalidate autocomplete="off">

            <p class="form__seccion">01 — DATOS DEL EJE</p>

            <div class="campo-grupo">
                <label for="diametro_eje_mm">Diámetro del eje</label>
                <div class="input-wrapper">
                    <input type="number" id="diametro_eje_mm" name="diametro_eje_mm"
                        placeholder="ej: 35" min="6" max="110" step="1" required>
                    <span class="input-unidad">mm</span>
                </div>
                <span class="campo-hint">Rango válido DIN 6885: 6 a 110 mm.</span>
            </div>

            <div class="campo-grupo">
                <label for="torque_nmm">Torque transmitido</label>
                <div class="input-wrapper">
                    <input type="number" id="torque_nmm" name="torque_nmm"
                        placeholder="ej: 32000" min="1" step="1" required>
                    <span class="input-unidad">N·mm</span>
                </div>
                <span class="campo-hint">Torque nominal sobre el eje.</span>
            </div>

            <p class="form__seccion">02 — MATERIAL</p>

            <div class="campo-grupo">
                <label for="material-chaveta">Material</label>
                <select id="material-chaveta">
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
                        placeholder="ej: 310" min="1" step="1" required>
                    <span class="input-unidad">MPa</span>
                </div>
                <span class="campo-hint">Se autocompleta al seleccionar material.</span>
            </div>

            <div class="info-box">
                <p class="info-box__titulo">REFERENCIA · TABLA DIN 6885</p>
                <div class="info-box__fila">
                    <span>Ø 22–30 mm</span><span>b=8 h=7</span>
                </div>
                <div class="info-box__fila">
                    <span>Ø 30–38 mm</span><span>b=10 h=8</span>
                </div>
                <div class="info-box__fila">
                    <span>Ø 38–44 mm</span><span>b=12 h=8</span>
                </div>
                <div class="info-box__fila">
                    <span>Ø 44–50 mm</span><span>b=14 h=9</span>
                </div>
            </div>

            <div id="error-chaveta" class="panel-error" style="display:none;"></div>
            <button type="submit" class="btn-calcular">CALCULAR CHAVETA</button>

        </form>`;

    const selector = panel.querySelector("#material-chaveta");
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