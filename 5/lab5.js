'use strict';

const canvas = document.getElementById('scene');
const animationButton = document.getElementById('toggle-animation');
const resetButton = document.getElementById('reset-view');
const status = document.getElementById('status');

const colors = [
    [0.20, 0.67, 0.98], [0.97, 0.56, 0.24], [0.40, 0.78, 0.45],
    [0.69, 0.51, 0.93], [0.99, 0.76, 0.29], [0.88, 0.38, 0.48],
];

const cube = {
    vertices: [
        [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1],
        [-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1],
    ],
    faces: [
        [0, 1, 2, 3], [1, 5, 6, 2], [5, 4, 7, 6],
        [4, 0, 3, 7], [3, 2, 6, 7], [4, 5, 1, 0],
    ],
};

const pyramid = {
    vertices: [
        [-1, -1, -1], [1, -1, -1], [0, -1, 1.15], [0, 1.15, 0],
    ],
    faces: [[0, 1, 2], [0, 3, 1], [1, 3, 2], [2, 3, 0]],
};

// WebGL читает матрицы по столбцам: элемент строки r и столбца c лежит по индексу c * 4 + r.
function multiplyMatrices(left, right) {
    const result = new Float32Array(16);
    for (let column = 0; column < 4; column += 1) {
        for (let row = 0; row < 4; row += 1) {
            for (let k = 0; k < 4; k += 1) {
                result[column * 4 + row] += left[k * 4 + row] * right[column * 4 + k];
            }
        }
    }
    return result;
}

function translation(x, y, z) {
    return new Float32Array([
        1, 0, 0, 0,
        0, 1, 0, 0,
        0, 0, 1, 0,
        x, y, z, 1,
    ]);
}

function rotationX(angle) {
    const c = Math.cos(angle);
    const s = Math.sin(angle);
    return new Float32Array([
        1, 0, 0, 0,
        0, c, s, 0,
        0, -s, c, 0,
        0, 0, 0, 1,
    ]);
}

function rotationY(angle) {
    const c = Math.cos(angle);
    const s = Math.sin(angle);
    return new Float32Array([
        c, 0, -s, 0,
        0, 1, 0, 0,
        s, 0, c, 0,
        0, 0, 0, 1,
    ]);
}

function orthographicProjection(halfWidth, halfHeight, halfDepth) {
    return new Float32Array([
        1 / halfWidth, 0, 0, 0,
        0, 1 / halfHeight, 0, 0,
        0, 0, -1 / halfDepth, 0,
        0, 0, 0, 1,
    ]);
}

function makeVertexData({ vertices, faces }) {
    const data = [];
    faces.forEach((face, faceIndex) => {
        const color = colors[faceIndex];
        for (let i = 1; i < face.length - 1; i += 1) {
            for (const index of [face[0], face[i], face[i + 1]]) {
                data.push(...vertices[index], ...color);
            }
        }
    });
    return new Float32Array(data);
}

function initProgram(gl) {
    const program = gl.createProgram();
    if (!program) throw new Error('Не удалось создать программу WebGL.');

    for (const [type, id] of [[gl.VERTEX_SHADER, 'vertex-shader'], [gl.FRAGMENT_SHADER, 'fragment-shader']]) {
        const shader = gl.createShader(type);
        if (!shader) throw new Error('Не удалось создать шейдер.');
        gl.shaderSource(shader, document.getElementById(id).textContent);
        gl.compileShader(shader);
        if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
            throw new Error(gl.getShaderInfoLog(shader));
        }
        gl.attachShader(program, shader);
        gl.deleteShader(shader);
    }

    gl.linkProgram(program);
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
        throw new Error(gl.getProgramInfoLog(program));
    }
    gl.useProgram(program);
    return program;
}

function initMesh(gl, shape, centerX, angleOffset) {
    const data = makeVertexData(shape);
    const buffer = gl.createBuffer();
    if (!buffer) throw new Error('Не удалось создать буфер вершин.');
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
    gl.bufferData(gl.ARRAY_BUFFER, data, gl.STATIC_DRAW);
    return { buffer, count: data.length / 6, centerX, angleOffset };
}

function start() {
    const gl = canvas.getContext('webgl', { antialias: true });
    if (!gl) throw new Error('Этот браузер не смог открыть контекст WebGL.');

    const program = initProgram(gl);
    const positionLocation = gl.getAttribLocation(program, 'aPosition');
    const colorLocation = gl.getAttribLocation(program, 'aColor');
    const modelLocation = gl.getUniformLocation(program, 'uModel');
    const projectionLocation = gl.getUniformLocation(program, 'uProjection');
    const meshes = [initMesh(gl, cube, -1.65, 0), initMesh(gl, pyramid, 1.65, -Math.PI / 6)];

    gl.enableVertexAttribArray(positionLocation);
    gl.enableVertexAttribArray(colorLocation);
    gl.enable(gl.DEPTH_TEST);
    gl.clearColor(0.06, 0.09, 0.15, 1);
    gl.viewport(0, 0, canvas.width, canvas.height);

    const halfWidth = 3.65;
    const halfHeight = halfWidth * canvas.height / canvas.width;
    gl.uniformMatrix4fv(projectionLocation, false, orthographicProjection(halfWidth, halfHeight, 6));

    const initialAngle = Math.PI / 5;
    const tilt = rotationX(Math.PI / 9);
    const angularSpeed = Math.PI / 6;
    let angle = initialAngle;
    let frameId = null;
    let previousTime = null;

    function drawScene() {
        gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
        for (const { buffer, count, centerX, angleOffset } of meshes) {
            const rotation = multiplyMatrices(tilt, rotationY(angle + angleOffset));
            const model = multiplyMatrices(translation(centerX, 0, 0), rotation);
            gl.uniformMatrix4fv(modelLocation, false, model);
            gl.bindBuffer(gl.ARRAY_BUFFER, buffer);
            const bytes = Float32Array.BYTES_PER_ELEMENT;
            gl.vertexAttribPointer(positionLocation, 3, gl.FLOAT, false, 6 * bytes, 0);
            gl.vertexAttribPointer(colorLocation, 3, gl.FLOAT, false, 6 * bytes, 3 * bytes);
            gl.drawArrays(gl.TRIANGLES, 0, count);
        }
    }

    function animate(time) {
        if (previousTime !== null) {
            const seconds = (time - previousTime) / 1000;
            angle = (angle + angularSpeed * seconds) % (2 * Math.PI);
        }
        previousTime = time;
        drawScene();
        frameId = requestAnimationFrame(animate);
    }

    function toggleAnimation() {
        if (frameId === null) {
            frameId = requestAnimationFrame(animate);
            animationButton.textContent = 'Пауза';
        } else {
            cancelAnimationFrame(frameId);
            frameId = null;
            previousTime = null;
            animationButton.textContent = 'Продолжить';
        }
    }

    animationButton.addEventListener('click', toggleAnimation);
    resetButton.addEventListener('click', () => {
        angle = initialAngle;
        previousTime = null;
        drawScene();
    });
    drawScene();
    animationButton.disabled = false;
    resetButton.disabled = false;
    toggleAnimation();
}

try {
    start();
} catch (error) {
    status.textContent = error.message;
    console.error(error);
}
