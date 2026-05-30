const socket = io();
let scene, camera, renderer, controls, satMesh, conjunctionLine, earthGroup;
let debrisMeshes = {};

function init() {
    scene = new THREE.Scene();
    camera = new THREE.PerspectiveCamera(60, (window.innerWidth - 380) / window.innerHeight, 0.1, 1000);
    camera.position.set(45, 30, 45);

    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setSize(window.innerWidth - 380, window.innerHeight);
    document.getElementById('viewport').appendChild(renderer.domElement);

    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;

    // --- High Visibility Globe ---
    earthGroup = new THREE.Group();
    const core = new THREE.Mesh(new THREE.SphereGeometry(5.9, 64, 64), new THREE.MeshPhongMaterial({ color: 0x050b1a }));
    const grid = new THREE.Mesh(new THREE.SphereGeometry(6, 40, 40), new THREE.MeshPhongMaterial({ color: 0x58a6ff, wireframe: true, transparent: true, opacity: 0.4 }));
    earthGroup.add(core, grid);
    scene.add(earthGroup);

    scene.add(new THREE.AmbientLight(0xffffff, 0.4));
    const sun = new THREE.DirectionalLight(0xffffff, 1);
    sun.position.set(20, 10, 20);
    scene.add(sun);

    satMesh = new THREE.Mesh(new THREE.SphereGeometry(0.35, 12, 12), new THREE.MeshBasicMaterial({ color: 0x58a6ff }));
    scene.add(satMesh);

    conjunctionLine = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xf85149, transparent: true, opacity: 0 }));
    scene.add(conjunctionLine);

    animate();
}

socket.on('ssa_update', (data) => {
    // Update Main Satellite
    satMesh.position.set(data.main.x, data.main.y, data.main.z);

    // Update Debris Cloud
    data.traffic.forEach(deb => {
        if (!debrisMeshes[deb.id]) {
            const m = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 8), new THREE.MeshBasicMaterial({ color: 0x3fb950 }));
            scene.add(m);
            debrisMeshes[deb.id] = m;
        }
        debrisMeshes[deb.id].position.set(deb.x, deb.y, deb.z);
    });

    updateUI(data.analysis);
});

function updateUI(analysis) {
    const distEl = document.getElementById('ui-dist');
    const statusEl = document.getElementById('ui-status');
    const count = analysis.counts;
    const total = count.red + count.yellow + count.green;

    document.getElementById('bar-red').style.width = (count.red/total*100) + "%";
    document.getElementById('bar-yellow').style.width = (count.yellow/total*100) + "%";
    document.getElementById('count-red').innerText = count.red;
    document.getElementById('count-yellow').innerText = count.yellow;
    document.getElementById('ui-id').innerText = analysis.nearest_id;
    distEl.innerText = analysis.distance_km + " KM";

    if (analysis.distance_km < 550) {
        statusEl.className = "alert-tag tag-red"; statusEl.innerText = "Critical Conjunction";
        distEl.style.color = "var(--risk-red)";
        document.getElementById('ui-countdown').innerText = "T-00:14:02";
        const target = debrisMeshes[analysis.nearest_id];
        if(target) {
            conjunctionLine.geometry.setFromPoints([satMesh.position, target.position]);
            conjunctionLine.material.opacity = 1;
        }
    } else if (analysis.distance_km < 1400) {
        statusEl.className = "alert-tag tag-yellow"; statusEl.innerText = "Proximity Alert";
        distEl.style.color = "var(--risk-yellow)";
        document.getElementById('ui-countdown').innerText = "T-01:12:44";
        conjunctionLine.material.opacity = 0;
    } else {
        statusEl.className = "alert-tag tag-green"; statusEl.innerText = "Nominal Status";
        distEl.style.color = "var(--risk-green)";
        document.getElementById('ui-countdown').innerText = "T-SAFE";
        conjunctionLine.material.opacity = 0;
    }
}

function animate() {
    requestAnimationFrame(animate);
    controls.update();
    earthGroup.rotation.y += 0.001;
    renderer.render(scene, camera);
}

init();
window.addEventListener('resize', () => {
    camera.aspect = (window.innerWidth - 380) / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth - 380, window.innerHeight);
});