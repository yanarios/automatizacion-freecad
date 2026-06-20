// =========================================
// components/eje.js
// Formulario completo para cálculo de eje escalonado
// =========================================

// Materiales comunes con su Sy (MPa) precargados
const MATERIALES = [
    { nombre: "Acero 1020 (HR)",        sy: 210 },
    { nombre: "Acero 1045 (HR)",        sy: 310 },
    { nombre: "Acero 1045 (T/T)",       sy: 530 },
    { nombre: "Acero 4140 (T/T)",       sy: 655 },
    { nombre: "Acero 4340 (T/T)",       sy: 470 },
    { nombre: "Acero inoxidable 304",   sy: 215 },
    { nombre: "Personalizado",          sy: ""  },
];

export function renderEje(panel) {
    panel.innerHTML = `
        <h2 class="panel__titulo">Eje Escalonado</h2>
        <p class="panel__subtitulo">CÁLCULO POR TORSIÓN PURA · CRITERIO DE TRESCA · FS = 2.0</p>

        <form id="form-eje" novalidate autocomplete="off">

            <!-- SECCIÓN: Condiciones de operación -->
            <p class="form__seccion">01 — CONDICIONES DE OPERACIÓN</p>

            <div class="campo-grupo">
                <label for="potencia_kw">Potencia transmitida</label>
                <div class="input-wrapper">
                    <input
                        type="number" id="potencia_kw" name="potencia_kw"
                        placeholder="ej: 5.0" min="0.01" step="0.01"
                        required>
                    <span class="input-unidad">kW</span>
                </div>
                <span class="campo-hint">Potencia nominal del motor o transmisión.</span>
            </div>

            <div class="campo-grupo">
                <label for="rpm">Velocidad angular</label>
                <div class="input-wrapper">
                    <input
                        type="number" id="rpm" name="rpm"
                        placeholder="ej: 1450" min="1" step="1"
                        required>
                    <span class="input-unidad">RPM</span>
                </div>
                <span class="campo-hint">RPM nominales del eje en operación.</span>
            </div>

            <!-- SECCIÓN: Geometría -->
            <p class="form__seccion">02 — GEOMETRÍA</p>

            <div class="campo-grupo">
                <label for="distancia_mm">Distancia entre apoyos</label>
                <div class="input-wrapper">
                    <input
                        type="number" id="distancia_mm" name="distancia_mm"
                        placeholder="ej: 300" min="50" step="1"
                        required>
                    <span class="input-unidad">mm</span>
                </div>
                <span class="campo-hint">Largo total del eje entre rodamientos.</span>
            </div>

            <!-- SECCIÓN: Material -->
            <p class="form__seccion">03 — MATERIAL</p>

            <div class="campo-grupo">
                <label for="material-selector">Material</label>
                <select id="material-selector">
                    ${MATERIALES.map(m =>
                        `<option value="${m.sy}">${m.nombre}${m.sy ? ` — Sy ${m.sy} MPa` : ""}</option>`
                    ).join("")}
                </select>
            </div>

            <div class="campo-grupo">
                <label for="sy_mpa">Resistencia a la fluencia (Sy)</label>
                <div class="input-wrapper">
                    <input
                        type="number" id="sy_mpa" name="sy_mpa"
                        placeholder="ej: 310" min="1" step="1"
                        required>
                    <span class="input-unidad">MPa</span>
                </div>
                <span class="campo-hint">Se autocompleta al seleccionar material. Editá para personalizar.</span>
            </div>

            <!-- ERROR inline -->
            <div id="error-eje" class="panel-error" style="display:none;"></div>

            <button type="submit" class="btn-calcular">CALCULAR EJE</button>

        </form>`;

    // Autocompletar Sy al cambiar material
    const selector = panel.querySelector("#material-selector");
    const inputSy  = panel.querySelector("#sy_mpa");

    selector.addEventListener("change", () => {
        const val = selector.value;
        if (val !== "") {
            inputSy.value = val;
            inputSy.dispatchEvent(new Event("input"));
        } else {
            inputSy.value = "";
            inputSy.focus();
        }
    });

    // Precargar primer material
    inputSy.value = MATERIALES[0].sy;

    // Validación visual en tiempo real
    panel.querySelectorAll("input[required]").forEach(input => {
        input.addEventListener("input", () => validarCampo(input));
        input.addEventListener("blur",  () => validarCampo(input));
    });

    // Validación del form antes de submit
    const form = panel.querySelector("#form-eje");
    form.addEventListener("submit", (e) => {
        const valido = validarForm(form);
        if (!valido) e.stopImmediatePropagation();
    });
}

// =========================================
// VALIDACIÓN
// =========================================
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

function validarForm(form) {
    const inputs  = form.querySelectorAll("input[required]");
    const errores = [...inputs].map(validarCampo);
    const hayError = errores.includes(false);

    const divError = form.querySelector("#error-eje");
    if (hayError) {
        divError.textContent = "Completá todos los campos correctamente antes de calcular.";
        divError.style.display = "block";
    } else {
        divError.style.display = "none";
    }

    return !hayError;
}