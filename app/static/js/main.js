document.addEventListener('DOMContentLoaded', () => {
    const dropZone = document.getElementById('drop-zone');
    const fileInput = document.getElementById('file-input');
    const processInfo = document.getElementById('process-info');
    const selectedFilename = document.getElementById('selected-filename');
    const cancelFile = document.getElementById('cancel-file');
    const processBtn = document.getElementById('process-btn');
    const compressMode = document.getElementById('compress-mode');
    const decompressMode = document.getElementById('decompress-mode');
    const loading = document.getElementById('loading');
    const uploadCard = document.querySelector('.upload-card');
    const resultCard = document.getElementById('result-card');
    const resetBtn = document.getElementById('reset-btn');
    const sendToLab = document.getElementById('send-to-lab');

    let mode = 'compress';
    let currentFile = null;
    let barChart = null;
    let pieChart = null;

    // --- Modal Elements ---
    const loginModal = document.getElementById('login-modal');
    const signupModal = document.getElementById('signup-modal');
    const openLogin = document.getElementById('open-login');
    const openSignup = document.getElementById('open-signup');
    const closeModals = document.querySelectorAll('.close-modal');
    const switchToSignup = document.getElementById('switch-to-signup');
    const switchToLogin = document.getElementById('switch-to-login');
    const loginForm = document.getElementById('login-form');
    const signupForm = document.getElementById('signup-form');

    // --- Authentication Logic ---
    async function checkAuthStatus() {
        try {
            const res = await fetch('/user_status');
            if (!res.ok) throw new Error('Auth status fetch failed');
            const data = await res.json();
            if (data.is_logged_in) {
                // UI specifically for history section (still needed if history section is not server-rendered)
                document.getElementById('history-section')?.classList.remove('hidden');
                loadHistory();
            }
        } catch (e) {
            console.warn('Auth check failed:', e);
        }
    }

    checkAuthStatus();

    // --- Modal Logic ---
    if (openLogin) openLogin.onclick = () => loginModal.classList.add('show');
    if (openSignup) openSignup.onclick = () => signupModal.classList.add('show');

    closeModals.forEach(btn => {
        btn.onclick = () => {
            loginModal.classList.remove('show');
            signupModal.classList.remove('show');
        };
    });

    window.onclick = (e) => {
        if (e.target == loginModal) loginModal.classList.remove('show');
        if (e.target == signupModal) signupModal.classList.remove('show');
    };

    if (switchToSignup) {
        switchToSignup.onclick = () => {
            loginModal.classList.remove('show');
            signupModal.classList.add('show');
        };
    }

    if (switchToLogin) {
        switchToLogin.onclick = () => {
            signupModal.classList.remove('show');
            loginModal.classList.add('show');
        };
    }

    // --- AJAX Auth ---
    if (loginForm) {
        loginForm.onsubmit = async (e) => {
            e.preventDefault();
            const email = document.getElementById('login-email').value;
            const password = document.getElementById('login-password').value;
            try {
                const res = await fetch('/login', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });
                const result = await res.json();
                if (result.success) window.location.reload();
                else alert(result.error);
            } catch (err) {
                alert('Login failed. Please try again.');
            }
        };
    }

    if (signupForm) {
        signupForm.onsubmit = async (e) => {
            e.preventDefault();
            const email = document.getElementById('signup-email').value;
            const password = document.getElementById('signup-password').value;
            try {
                const res = await fetch('/signup', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ email, password })
                });
                const result = await res.json();
                if (result.success) window.location.reload();
                else alert(result.error);
            } catch (err) {
                alert('Registration failed. Please try again.');
            }
        };
    }

    // --- History Logic ---
    async function loadHistory() {
        try {
            const res = await fetch('/history');
            if (!res.ok) return;
            const data = await res.json();
            const body = document.getElementById('history-body');
            body.innerHTML = '';
            data.forEach(item => {
                const tr = document.createElement('tr');
                tr.innerHTML = `
                    <td>${item.filename}</td>
                    <td><span class="badge ${item.mode}">${item.mode}</span></td>
                    <td>${item.original_size ? formatBytes(item.original_size) : '-'}</td>
                    <td>${item.compressed_size ? formatBytes(item.compressed_size) : '-'}</td>
                    <td>${item.timestamp}</td>
                    <td><a href="${item.download_url}" class="btn-text">Download</a></td>
                `;
                body.appendChild(tr);
            });
        } catch (e) {
            console.warn('History load failed:', e);
        }
    }

    // --- Compression Logic (existing) ---
    compressMode.addEventListener('click', () => {
        mode = 'compress';
        compressMode.classList.add('active');
        decompressMode.classList.remove('active');
    });

    decompressMode.addEventListener('click', () => {
        mode = 'decompress';
        decompressMode.classList.add('active');
        compressMode.classList.remove('active');
    });

    dropZone.addEventListener('click', () => fileInput.click());

    fileInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) handleFile(e.target.files[0]);
    });

    dropZone.addEventListener('dragover', (e) => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));

    dropZone.addEventListener('drop', (e) => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        if (e.dataTransfer.files.length > 0) handleFile(e.dataTransfer.files[0]);
    });

    function handleFile(file) {
        currentFile = file;
        selectedFilename.textContent = file.name;
        dropZone.classList.add('hidden');
        processInfo.classList.remove('hidden');
    }

    cancelFile.addEventListener('click', () => {
        currentFile = null;
        fileInput.value = '';
        dropZone.classList.remove('hidden');
        processInfo.classList.add('hidden');
    });

    sendToLab.addEventListener('click', async () => {
        if (!currentFile) return;
        
        // Only support text for visualization
        const ext = currentFile.name.split('.').pop().toLowerCase();
        if (!['txt', 'md', 'json', 'js', 'py', 'html', 'css'].includes(ext)) {
            alert('The Lab currently only supports visualizing text-based files.');
            return;
        }

        const reader = new FileReader();
        reader.onload = function(e) {
            const text = e.target.result;
            sessionStorage.setItem('lab_input', text);
            window.location.href = '/lab';
        };
        reader.readAsText(currentFile);
    });

    processBtn.addEventListener('click', async () => {
        if (!currentFile) return;
        const formData = new FormData();
        formData.append('file', currentFile);
        formData.append('mode', mode);
        processInfo.classList.add('hidden');
        loading.classList.remove('hidden');

        try {
            const response = await fetch('/process', { method: 'POST', body: formData });
            const result = await response.json();
            if (result.success) {
                showResults(result);
                loadHistory(); 
            } else {
                alert('Error: ' + result.error);
                resetUI();
            }
        } catch (error) {
            alert('An error occurred during processing.');
            resetUI();
        } finally {
            loading.classList.add('hidden');
        }
    });

    function showResults(data) {
        uploadCard.classList.add('hidden');
        resultCard.classList.remove('hidden');
        document.getElementById('download-link').href = `/download/${data.filename}`;

        if (data.mode === 'compress') {
            document.querySelector('.stats-grid').classList.remove('hidden');
            document.querySelector('.charts-container').classList.remove('hidden');
            document.getElementById('orig-size').textContent = formatBytes(data.stats.original_size);
            document.getElementById('comp-size').textContent = formatBytes(data.stats.compressed_size);
            document.getElementById('saved-percent').textContent = data.stats.saved + '%';
            renderCharts(data.stats);
        } else {
            document.querySelector('.stats-grid').classList.add('hidden');
            document.querySelector('.charts-container').classList.add('hidden');
        }
    }

    function renderCharts(stats) {
        if (barChart) barChart.destroy();
        if (pieChart) pieChart.destroy();
        const ctxBar = document.getElementById('barChart').getContext('2d');
        barChart = new Chart(ctxBar, {
            type: 'bar',
            data: {
                labels: ['Original', 'Compressed'],
                datasets: [{
                    label: 'Size (Bytes)',
                    data: [stats.original_size, stats.compressed_size],
                    backgroundColor: ['#262626', '#ef4444'],
                    borderRadius: 8
                }]
            },
            options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true } } }
        });

        const ctxPie = document.getElementById('pieChart').getContext('2d');
        pieChart = new Chart(ctxPie, {
            type: 'doughnut',
            data: {
                labels: ['Compressed', 'Saved'],
                datasets: [{
                    data: [stats.compressed_size, stats.original_size - stats.compressed_size],
                    backgroundColor: ['#ef4444', '#262626'],
                    hoverOffset: 4
                }]
            },
            options: { responsive: true, cutout: '70%', plugins: { legend: { position: 'bottom' } } }
        });
    }

    resetBtn.addEventListener('click', resetUI);
    function resetUI() {
        uploadCard.classList.remove('hidden');
        resultCard.classList.add('hidden');
        dropZone.classList.remove('hidden');
        processInfo.classList.add('hidden');
        currentFile = null;
        fileInput.value = '';
    }

    function formatBytes(bytes, decimals = 2) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const dm = decimals < 0 ? 0 : decimals;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
    }
});
