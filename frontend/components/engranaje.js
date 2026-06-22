export async function renderEngranaje(panel) {
    let materiales = [];
    try {
        const res = await fetch("http://localhost:5000/api/materiales/engranaje");
        materiales = await res.json();
    } catch {
        materiales = [];
    }

    panel.innerHTML = `
        <h2 class="panel__titulo">Engranaje Recto</h2>
        <p class="panel__subtitulo">PERFIL DE EVOLVENTE · LEWIS + BARTH · FS = 2.0</p>

        <form id="form-engranaje" novalidate autocomplete="off">

            <p class="form__seccion">01 — TRANSMISIÓN</p>

            <div class="campo-grupo">
                <label for="potencia_kw">Potencia</label>
                <div class="input-wrapper">
                    <input type="number" id="potencia_kw" name="potencia_kw"
                        placeholder="ej: 5.0" min="0.01" step="0.01" required>
                    <span class="input-unidad">kW</span>
                </div>
                <span class="campo-hint">Potencia nominal transmitida.</span>
            </div>

            <div class="campo-grupo">
                <label for="rpm_entrada">RPM de entrada</label>
                <div class="input-wrapper">
                    <input type="number" id="rpm_entrada" name="rpm_entrada"
                        placeholder="ej: 1450" min="1" step="1" required>
                    <span class="input-unidad">RPM</span>
                </div>
                <span class="campo-hint">Velocidad del piñón conductor.</span>
            </div>

            <div class="campo-grupo">
                <label for="relacion_transmision">Relación de transmisión</label>
                <div class="input-wrapper">
                    <input type="number" id="relacion_transmision" name="relacion_transmision"
                        placeholder="ej: 3.0" min="1" step="0.1" required>
                    <span class="input-unidad">i</span>
                </div>
                <span class="campo-hint">i = Z_corona / Z_piñón. Ej: 3 significa reducción 3:1.</span>
            </div>

            <p class="form__seccion">02 — GEOMETRÍA DEL DIENTE</p>

            <div class="campo-grupo">
                <label for="modulo">Módulo normalizado</label>
                <div class="input-wrapper">
                    <input type="number" id="modulo" name="modulo"
                        placeholder="ej: 3" min="1" step="0.5" required>
                    <span class="input-unidad">m</span>
                </div>
                <span class="campo-hint">Módulos comunes: 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10.</span>
            </div>

            <div class="campo-grupo">
                <label for="dientes_pinon">Dientes del piñón (Z1)</label>
                <div class="input-wrapper">
                    <input type="number" id="dientes_pinon" name="dientes_pinon"
                        placeholder="ej: 20" min="12" step="1" required>
                    <span class="input-unidad">Z</span>
                </div>
                <span class="campo-hint">Mínimo 12 dientes para evitar interferencia.</span>
            </div>

            <div class="campo-grupo">
                <label for="diametro_agujero">Diámetro del agujero central</label>
                <div class="input-wrapper">
                    <input type="number" id="diametro_agujero" name="diametro_agujero"
                        placeholder="ej: 20" min="5" step="1" required>
                    <span class="input-unidad">mm</span>
                </div>
                <span class="campo-hint">Eje donde irá montado el engranaje.</span>
            </div>

            <p class="form__seccion">03 — MATERIAL</p>

            <div class="campo-grupo">
                <label for="material-engranaje">Material</label>
                <select id="material-engranaje">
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
                        placeholder="ej: 530" min="1" step="1" required>
                    <span class="input-unidad">MPa</span>
                </div>
                <span class="campo-hint">Se autocompleta al seleccionar material.</span>
            </div>

            <div class="info-box">
                <p class="info-box__titulo">REFERENCIA · MÓDULOS NORMALIZADOS (ISO 54)</p>
                <div class="info-box__fila">
                    <span>m = 1 – 2</span><span>Transmisiones de precisión</span>
                </div>
                <div class="info-box__fila info-box__fila--activo">
                    <span>m = 3 – 5</span><span>Uso general industrial</span>
                </div>
                <div class="info-box__fila">
                    <span>m = 6 – 10</span><span>Transmisiones pesadas</span>
                </div>
            </div>

            <div id="error-engranaje" class="panel-error" style="display:none;"></div>
            <button type="submit" class="btn-calcular">CALCULAR ENGRANAJE</button>

        </form>`;

    const selector = panel.querySelector("#material-engranaje");
    const inputSy  = panel.querySelector("#sy_mpa");

    if (materiales.length > 0) inputSy.value = materiales[0].sy_mpa;

    selector.addEventListener("change", () => {
        if (selector.value !== "") {
            inputSy.value = selector.value;
            inputSy.dispatchEvent(new Event("input"));
            inputSy.closest(".campo-grupo").querySelector(".campo-hint").textContent =
                "Se autocompleta al seleccionar material.";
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