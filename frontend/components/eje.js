export async function renderEje(panel) {
    let materiales = [];
    try {
        const res = await fetch("http://localhost:5000/api/materiales/eje");
        materiales = await res.json();
    } catch {
        materiales = [];
    }

    panel.innerHTML = `
        <h2 class="panel__titulo">Eje Escalonado</h2>
        <p class="panel__subtitulo">CÁLCULO POR TORSIÓN PURA · CRITERIO DE TRESCA · FS = 2.0</p>

        <form id="form-eje" novalidate autocomplete="off">

            <p class="form__seccion">01 — CONDICIONES DE OPERACIÓN</p>

            <div class="campo-grupo">
                <label for="potencia_kw">Potencia transmitida</label>
                <div class="input-wrapper">
                    <input type="number" id="potencia_kw" name="potencia_kw"
                        placeholder="ej: 5.0" min="0.01" step="0.01" required>
                    <span class="input-unidad">kW</span>
                </div>
                <span class="campo-hint">Potencia nominal del motor o transmisión.</span>
            </div>

            <div class="campo-grupo">
                <label for="rpm">Velocidad angular</label>
                <div class="input-wrapper">
                    <input type="number" id="rpm" name="rpm"
                        placeholder="ej: 1450" min="1" step="1" required>
                    <span class="input-unidad">RPM</span>
                </div>
                <span class="campo-hint">RPM nominales del eje en operación.</span>
            </div>

            <p class="form__seccion">02 — GEOMETRÍA</p>

            <div class="campo-grupo">
                <label for="distancia_mm">Distancia entre apoyos</label>
                <div class="input-wrapper">
                    <input type="number" id="distancia_mm" name="distancia_mm"
                        placeholder="ej: 300" min="50" step="1" required>
                    <span class="input-unidad">mm</span>
                </div>
                <span class="campo-hint">Largo total del eje entre rodamientos.</span>
            </div>

            <p class="form__seccion">03 — MATERIAL</p>

            <div class="campo-grupo">
                <label for="material-selector">Material</label>
                <select id="material-selector">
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
                <span class="campo-hint">Se autocompleta al seleccionar material. Editá para personalizar.</span>
            </div>

            <div id="error-eje" class="panel-error" style="display:none;"></div>
            <button type="submit" class="btn-calcular">CALCULAR EJE</button>

        </form>`;

    const selector = panel.querySelector("#material-selector");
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