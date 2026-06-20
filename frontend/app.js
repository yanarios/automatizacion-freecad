// =========================================
// CONFIGURACIÓN
// =========================================
const API_BASE = "http://localhost:5000/api/calcular";

import { renderEje }     from "./components/eje.js";
import { renderResorte } from "./components/resorte.js";

const COMPONENTES = {
    eje:     renderEje,
    resorte: renderResorte,
};

// =========================================
// ELEMENTOS DEL DOM
// =========================================
const panel      = document.getElementById("panel");
const resultados = document.getElementById("resultados");
const menuItems  = document.querySelectorAll(".menu__item");

// =========================================
// ROUTER
// =========================================
function cargarComponente(nombre) {
    const renderFn = COMPONENTES[nombre];
    if (!renderFn) return;

    panel.style.opacity = "0";
    panel.style.transform = "translateY(6px)";

    setTimeout(() => {
        panel.innerHTML = "";
        resultados.innerHTML = `<p class="resultados__placeholder">Los resultados aparecerán aquí.</p>`;

        renderFn(panel);

        const form = panel.querySelector("form");
        if (form) {
            form.addEventListener("submit", (e) => {
                e.preventDefault();
                if (!validarForm(form)) return;
                manejarCalculo(nombre, form);
            });
        }

        panel.style.transition = "opacity 0.22s ease, transform 0.22s ease";
        panel.style.opacity = "1";
        panel.style.transform = "translateY(0)";
    }, 160);
}

// =========================================
// VALIDACIÓN (centralizada acá)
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

    const divError = form.querySelector("[id^='error-']");
    if (divError) {
        divError.textContent = hayError ? "Completá todos los campos correctamente." : "";
        divError.style.display = hayError ? "block" : "none";
    }

    return !hayError;
}

// =========================================
// CÁLCULO — fetch a Flask
// =========================================
async function manejarCalculo(componente, form) {
    const btn = form.querySelector(".btn-calcular");
    const textoOriginal = btn.textContent;
    const datos = obtenerDatosForm(form);

    btn.textContent = "CALCULANDO...";
    btn.disabled = true;
    mostrarCargando();

    try {
        const res  = await fetch(`${API_BASE}/${componente}`, {
            method:  "POST",
            headers: { "Content-Type": "application/json" },
            body:    JSON.stringify(datos),
        });

        const json = await res.json();

        if (!res.ok || json.status === "error") {
            mostrarError(json.mensaje || "Error desconocido.");
        } else {
            mostrarResultados(json, componente);
        }

    } catch (err) {
        mostrarError("No se pudo conectar con el servidor. ¿Está corriendo Flask?");
    } finally {
        btn.textContent = textoOriginal;
        btn.disabled = false;
    }
}

// =========================================
// HELPERS — formulario
// =========================================
function obtenerDatosForm(form) {
    const datos = {};
    form.querySelectorAll("input[name], select[name]").forEach(el => {
        datos[el.name] = el.value;
    });
    return datos;
}

// =========================================
// RENDER — resultados
// =========================================
function mostrarCargando() {
    resultados.innerHTML = `
        <p class="resultados__placeholder">
            <span class="loader"></span> Procesando...
        </p>`;
}

function mostrarError(mensaje) {
    resultados.innerHTML = `
        <div class="badge badge--error">ERROR</div>
        <div class="panel-error">${mensaje}</div>`;
}

let ultimoResultado  = null;
let ultimoComponente = null;

function mostrarResultados(data, componente) {
    ultimoResultado  = data;
    ultimoComponente = componente;

    let html = `<div class="badge badge--success">✓ CÁLCULO EXITOSO</div>`;

    for (const [seccion, valores] of Object.entries(data)) {
        if (seccion === "status") continue;
        if (typeof valores !== "object") continue;

        html += `
        <p class="resultados__titulo">${formatearTitulo(seccion)}</p>
        <div class="resultado-card">
            ${Object.entries(valores).map(([k, v]) => `
                <div class="resultado-fila">
                    <span class="resultado-fila__key">${formatearClave(k)}</span>
                    <span class="resultado-fila__val">${v}</span>
                </div>`).join("")}
        </div>`;
    }

    html += `<button class="btn-generar" id="btn-3d">⬡ GENERAR MODELO 3D</button>`;
    html += `<div id="resultado-3d"></div>`;

    resultados.style.opacity = "0";
    resultados.innerHTML = html;
    resultados.style.transition = "opacity 0.25s ease";
    requestAnimationFrame(() => { resultados.style.opacity = "1"; });

    document.getElementById("btn-3d").addEventListener("click", generarModelo3D);
}

// =========================================
// GENERAR 3D
// =========================================
async function generarModelo3D() {
    const btn = document.getElementById("btn-3d");
    const div = document.getElementById("resultado-3d");
    btn.textContent = "GENERANDO...";
    btn.disabled = true;
    div.innerHTML = `<p class="resultados__placeholder"><span class="loader"></span> Generando modelo...</p>`;

    try {
        const geometria = ultimoResultado.geometria_mm;
        const res  = await fetch(`http://localhost:5000/api/modelar/${ultimoComponente}`, {
            method:  "POST",
            headers: { "Content-Type": "application/json" },
            body:    JSON.stringify(geometria),
        });
        const json = await res.json();

        if (json.status === "success") {
            const urlStl  = `http://localhost:5000/salidas/${json.stl.split("\\").pop()}`;
            const urlStep = `http://localhost:5000/salidas/${json.archivo.split("\\").pop()}`;

            div.innerHTML = `
                <div class="badge badge--success">✓ MODELO GENERADO</div>
                <div id="visor-3d"></div>
                <button class="btn-descargar" id="btn-descargar">⬇ DESCARGAR STEP</button>`;

            cargarVisor3D(urlStl);

            document.getElementById("btn-descargar").addEventListener("click", () => {
                const a = document.createElement("a");
                a.href = urlStep;
                a.download = json.archivo.split("\\").pop();
                a.click();
            });
        } else {
            div.innerHTML = `<div class="panel-error">${json.mensaje}</div>`;
        }
    } catch (err) {
        div.innerHTML = `<div class="panel-error">No se pudo conectar con el servidor.</div>`;
    } finally {
        btn.textContent = "⬡ GENERAR MODELO 3D";
        btn.disabled = false;
    }
}

function cargarVisor3D(urlStl) {
    const visor = document.getElementById("visor-3d");
    visor.innerHTML = `<canvas id="canvas-3d"></canvas>`;

    const script = document.createElement("script");
    script.src = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js";
    script.onload = () => {
        const loaderScript = document.createElement("script");
        loaderScript.src = "https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/STLLoader.js";
        loaderScript.onload = () => iniciarVisor(urlStl);
        document.head.appendChild(loaderScript);
    };
    document.head.appendChild(script);
}

function iniciarVisor(urlStl) {
    const canvas  = document.getElementById("canvas-3d");
    const width   = canvas.parentElement.clientWidth;
    const height  = 320;
    canvas.width  = width;
    canvas.height = height;

    const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    renderer.setSize(width, height);
    renderer.setPixelRatio(window.devicePixelRatio);

    const scene  = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, width / height, 0.1, 10000);

    scene.add(new THREE.AmbientLight(0xffffff, 0.5));
    const dirLight = new THREE.DirectionalLight(0x00d4ff, 1.2);
    dirLight.position.set(1, 2, 3);
    scene.add(dirLight);
    const dirLight2 = new THREE.DirectionalLight(0xffffff, 0.4);
    dirLight2.position.set(-2, -1, -1);
    scene.add(dirLight2);

    const loader = new THREE.STLLoader();
    loader.load(urlStl, (geometry) => {
        geometry.computeBoundingBox();
        const box    = geometry.boundingBox;
        const center = new THREE.Vector3();
        box.getCenter(center);
        const size   = new THREE.Vector3();
        box.getSize(size);
        const maxDim = Math.max(size.x, size.y, size.z);

        geometry.translate(-center.x, -center.y, -center.z);

        const material = new THREE.MeshPhongMaterial({
            color:     0x00d4ff,
            specular:  0x222244,
            shininess: 80,
            wireframe: false,
        });

        const mesh = new THREE.Mesh(geometry, material);
        scene.add(mesh);
        camera.position.set(maxDim * 1.5, maxDim * 0.8, maxDim * 1.5);
        camera.lookAt(0, 0, 0);

        // Controles de órbita manual
        let isDragging = false, prevX = 0, prevY = 0;
        canvas.addEventListener("mousedown", (e) => { isDragging = true; prevX = e.clientX; prevY = e.clientY; });
        canvas.addEventListener("mouseup",   () => { isDragging = false; });
        canvas.addEventListener("mousemove", (e) => {
            if (!isDragging) return;
            const dx = e.clientX - prevX;
            const dy = e.clientY - prevY;
            mesh.rotation.y += dx * 0.01;
            mesh.rotation.x += dy * 0.01;
            prevX = e.clientX;
            prevY = e.clientY;
        });
        canvas.addEventListener("wheel", (e) => {
            camera.position.multiplyScalar(e.deltaY > 0 ? 1.1 : 0.9);
        });

        const animate = () => {
            requestAnimationFrame(animate);
            if (!isDragging) mesh.rotation.y += 0.003;
            renderer.render(scene, camera);
        };
        animate();
    });
}

// =========================================
// HELPERS — formato
// =========================================
function formatearTitulo(str) {
    return str.replace(/_/g, " ").toUpperCase();
}

function formatearClave(str) {
    return str.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
}

// =========================================
// NAVEGACIÓN
// =========================================
menuItems.forEach(item => {
    item.addEventListener("click", () => {
        menuItems.forEach(i => i.classList.remove("menu__item--activo"));
        item.classList.add("menu__item--activo");
        cargarComponente(item.dataset.componente);
    });
});

// =========================================
// INICIO
// =========================================
const inicial = document.querySelector(".menu__item--activo");
if (inicial) cargarComponente(inicial.dataset.componente);