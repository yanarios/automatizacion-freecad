// =========================================
// components/resorte.js
// Formulario completo para cálculo de resorte helicoidal de compresión
// =========================================

// Materiales comunes para resortes con su Sy (MPa)
const MATERIALES_RESORTE = [
    { nombre: "Acero al carbono (ASTM A228)",   sy: 800  },
    { nombre: "Acero inoxidable 302/304",        sy: 700  },
    { nombre: "Acero cromo-vanadio (ASTM A232)", sy: 900  },
    { nombre: "Acero cromo-silicio (ASTM A401)", sy: 1000 },
    { nombre: "Acero 1065 (templado)",           sy: 620  },
    { nombre: "Personalizado",                   sy: ""   },
];

// Tipos de extremo del resorte
const TIPOS_EXTREMO = [
    { valor: "escuadrado_rectificado", etiqueta: "Escuadrado y rectificado (más común)" },
    { valor: "escuadrado",             etiqueta: "Escuadrado sin rectificar" },
    { valor: "abierto",                etiqueta: "Extremo abierto (sin tratar)" },
    { valor: "cerrado",                etiqueta: "Cerrado sin rectificar" },
];

export function renderResorte(panel) {
    panel.innerHTML = `
        <h2 class="panel__titulo">Resorte Helicoidal</h2>
        <p class="panel__subtitulo">COMPRESIÓN · FACTOR DE WAHL · C = 8 · FS = 1.5</p>

        <form id="form-resorte" novalidate autocomplete="off">

            <!-- SECCIÓN: Condiciones de carga -->
            <p class="form__seccion">01 — CONDICIONES DE CARGA</p>

            <div class="campo-grupo">
                <label for="fuerza_max_n">Fuerza máxima</label>
                <div class="input-wrapper">
                    <input
                        type="number" id="fuerza_max_n" name="fuerza_max_n"
                        placeholder="ej: 500" min="0.1" step="0.1"
                        required>
                    <span class="input-unidad">N</span>
                </div>
                <span class="campo-hint">Carga máxima que debe soportar el resorte comprimido.</span>
            </div>

            <div class="campo-grupo">
                <label for="deflexion_mm">Deflexión requerida</label>
                <div class="input-wrapper">
                    <input
                        type="number" id="deflexion_mm" name="deflexion_mm"
                        placeholder="ej: 30" min="1" step="0.5"
                        required>
                    <span class="input-unidad">mm</span>
                </div>
                <span class="campo-hint">Compresión total bajo la fuerza máxima aplicada.</span>
            </div>

            <!-- SECCIÓN: Geometría y configuración -->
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

            <!-- SECCIÓN: Material -->
            <p class="form__seccion">03 — MATERIAL</p>

            <div class="campo-grupo">
                <label for="material-resorte">Material del alambre</label>
                <select id="material-resorte">
                    ${MATERIALES_RESORTE.map(m =>
                        `<option value="${m.sy}">${m.nombre}${m.sy ? ` — Sy ${m.sy} MPa` : ""}</option>`
                    ).join("")}
                </select>
            </div>

            <div class="campo-grupo">
                <label for="sy_mpa">Resistencia a la fluencia (Sy)</label>
                <div class="input-wrapper">
                    <input
                        type="number" id="sy_mpa" name="sy_mpa"
                        placeholder="ej: 800" min="1" step="1"
                        required>
                    <span class="input-unidad">MPa</span>
                </div>
                <span class="campo-hint">Se autocompleta al seleccionar material. Editá para personalizar.</span>
            </div>

            <!-- Referencia rápida -->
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

            <!-- ERROR inline -->
            <div id="error-resorte" class="panel-error" style="display:none;"></div>

            <button type="submit" class="btn-calcular">CALCULAR RESORTE</button>

        </form>`;

    // Autocompletar Sy al cambiar material
    const selector = panel.querySelector("#material-resorte");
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
    inputSy.value = MATERIALES_RESORTE[0].sy;

    // Validación visual en tiempo real
    panel.querySelectorAll("input[required]").forEach(input => {
        input.addEventListener("input", () => validarCampo(input));
        input.addEventListener("blur",  () => validarCampo(input));
    });

    // Validación del form antes de submit
    const form = panel.querySelector("#form-resorte");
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
    const inputs   = form.querySelectorAll("input[required]");
    const errores  = [...inputs].map(validarCampo);
    const hayError = errores.includes(false);

    const divError = form.querySelector("#error-resorte");
    if (hayError) {
        divError.textContent = "Completá todos los campos correctamente antes de calcular.";
        divError.style.display = "block";
    } else {
        divError.style.display = "none";
    }

    return !hayError;
}