document.addEventListener('DOMContentLoaded', () => {
    // Initialize Lucide Icons
    lucide.createIcons();

    // DOM Elements
    const dbStatusText = document.getElementById('dbStatusText');
    const knownFacesGrid = document.getElementById('knownFacesGrid');
    
    // Register Form elements
    const registerForm = document.getElementById('registerForm');
    const profileNameInput = document.getElementById('profileName');
    const registerDropzone = document.getElementById('registerDropzone');
    const registerFileInput = document.getElementById('registerFileInput');
    const registerFilename = document.getElementById('registerFilename');
    const registerPreview = document.getElementById('registerPreview');
    const registerPrompt = document.getElementById('registerPrompt');
    const registerAlert = document.getElementById('registerAlert');
    const btnRegister = document.getElementById('btnRegister');

    // Scanning elements
    const scanDropzone = document.getElementById('scanDropzone');
    const scanFileInput = document.getElementById('scanFileInput');
    const scanPreview = document.getElementById('scanPreview');
    const resultPlaceholder = document.getElementById('resultPlaceholder');
    const resultDisplay = document.getElementById('resultDisplay');
    const resultImage = document.getElementById('resultImage');
    const scannerLine = document.getElementById('scannerLine');
    const summaryCard = document.getElementById('summaryCard');
    const statDetected = document.getElementById('statDetected');
    const statRecognized = document.getElementById('statRecognized');
    const statUnknown = document.getElementById('statUnknown');
    const detectionsList = document.getElementById('detectionsList');

    // Backend URL
    const API_BASE = ''; // Same origin

    /* ─── INITIAL LOAD: GET KNOWN PROFILES ─── */
    async function loadKnownProfiles() {
        try {
            dbStatusText.textContent = "Loading database...";
            const response = await fetch(`${API_BASE}/api/known_faces`);
            if (!response.ok) throw new Error("Failed to load database");
            
            const profiles = await response.json();
            renderProfilesGrid(profiles);
            
            dbStatusText.textContent = `Database ready — ${profiles.length} profile(s) loaded`;
        } catch (error) {
            console.error(error);
            dbStatusText.textContent = "Database Offline";
        }
    }

    function renderProfilesGrid(profiles) {
        knownFacesGrid.innerHTML = '';
        if (profiles.length === 0) {
            knownFacesGrid.innerHTML = `
                <div style="grid-column: 1/-1; text-align: center; font-size: 0.8rem; color: var(--text-muted); padding: 1rem 0;">
                    No profiles registered.
                </div>
            `;
            return;
        }

        profiles.forEach(p => {
            const card = document.createElement('div');
            card.className = 'profile-card';
            
            card.innerHTML = `
                <div class="profile-thumb-wrapper">
                    <img src="${p.image}" class="profile-thumb" alt="${p.name}">
                </div>
                <span class="profile-name" title="${p.name}">${p.name}</span>
            `;
            knownFacesGrid.appendChild(card);
        });
    }

    /* ─── DRAG & DROP FOR REGISTER FORM ─── */
    registerDropzone.addEventListener('click', () => registerFileInput.click());
    
    registerFileInput.addEventListener('change', () => {
        if (registerFileInput.files.length > 0) {
            handleRegisterFileSelect(registerFileInput.files[0]);
        }
    });

    // Drag over/leave effects
    ['dragenter', 'dragover'].forEach(eventName => {
        registerDropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            registerDropzone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        registerDropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            registerDropzone.classList.remove('dragover');
        }, false);
    });

    registerDropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            registerFileInput.files = files; // Sync file input
            handleRegisterFileSelect(files[0]);
        }
    });

    function handleRegisterFileSelect(file) {
        registerFilename.textContent = `Selected: ${file.name}`;
        registerFilename.style.display = 'block';

        const reader = new FileReader();
        reader.onload = (e) => {
            registerPreview.src = e.target.result;
            registerPreview.style.display = 'block';
            registerPrompt.style.display = 'none';
        };
        reader.readAsDataURL(file);
    }

    /* ─── NEW PROFILE FORM SUBMISSION ─── */
    registerForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const name = profileNameInput.value.trim();
        const file = registerFileInput.files[0];
        
        if (!name || !file) {
            showAlert(registerAlert, 'Please enter a name and select a profile image.', 'error');
            return;
        }
        
        const formData = new FormData();
        formData.append('name', name);
        formData.append('file', file);
        
        try {
            btnRegister.disabled = true;
            btnRegister.innerHTML = `<i data-lucide="loader" class="animate-pulse"></i> Saving...`;
            lucide.createIcons();
            
            hideAlert(registerAlert);
            
            const response = await fetch(`${API_BASE}/api/upload_known`, {
                method: 'POST',
                body: formData
            });
            
            const resData = await response.json();
            
            if (!response.ok) {
                throw new Error(resData.detail || "Registration failed");
            }
            
            showAlert(registerAlert, `Successfully registered ${name}!`, 'success');
            
            // Reset form
            registerForm.reset();
            registerFilename.style.display = 'none';
            registerPreview.style.display = 'none';
            registerPreview.src = '';
            registerPrompt.style.display = 'block';
            
            // Reload grid
            await loadKnownProfiles();
            
        } catch (error) {
            console.error(error);
            showAlert(registerAlert, error.message, 'error');
        } finally {
            btnRegister.disabled = false;
            btnRegister.innerHTML = `<i data-lucide="save"></i> Register Profile`;
            lucide.createIcons();
        }
    });

    /* ─── SCANNER DRAG & DROP / SELECTION ─── */
    scanDropzone.addEventListener('click', () => scanFileInput.click());
    
    scanFileInput.addEventListener('change', () => {
        if (scanFileInput.files.length > 0) {
            handleScanFileSelect(scanFileInput.files[0]);
        }
    });

    ['dragenter', 'dragover'].forEach(eventName => {
        scanDropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            scanDropzone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        scanDropzone.addEventListener(eventName, (e) => {
            e.preventDefault();
            scanDropzone.classList.remove('dragover');
        }, false);
    });

    scanDropzone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0) {
            scanFileInput.files = files;
            handleScanFileSelect(files[0]);
        }
    });

    function handleScanFileSelect(file) {
        // Show input image preview
        const reader = new FileReader();
        reader.onload = (e) => {
            scanPreview.src = e.target.result;
            scanPreview.style.display = 'block';
            scanDropzone.querySelector('.dropzone-prompt').style.display = 'none';
            
            // Trigger auto-scan
            runFaceRecognition(file);
        };
        reader.readAsDataURL(file);
    }

    /* ─── RUN RECOGNITION SCAN ─── */
    async function runFaceRecognition(file) {
        // Prepare UI for scanning
        resultPlaceholder.style.display = 'none';
        resultDisplay.style.display = 'flex';
        resultImage.style.opacity = '0.3'; // Dim during scan
        resultImage.src = scanPreview.src; // Show placeholder raw image
        scannerLine.style.display = 'block'; // Turn on scanning bar
        summaryCard.style.display = 'none'; // Hide old summary
        
        const formData = new FormData();
        formData.append('file', file);
        
        try {
            // Fake brief delay for scanner line aesthetic effect (e.g. 1.2s)
            const [response] = await Promise.all([
                fetch(`${API_BASE}/api/detect`, {
                    method: 'POST',
                    body: formData
                }),
                new Promise(resolve => setTimeout(resolve, 1200))
            ]);
            
            const resData = await response.json();
            
            if (!response.ok) {
                throw new Error(resData.detail || "Scanning failed");
            }
            
            // Display Results
            resultImage.src = resData.annotated_image;
            resultImage.style.opacity = '1';
            
            // Render Stats
            statDetected.textContent = resData.total_faces;
            
            const knownCount = resData.faces.filter(f => f.name !== 'Unknown').length;
            statRecognized.textContent = knownCount;
            statUnknown.textContent = resData.total_faces - knownCount;
            
            // Render list
            renderDetectionsList(resData.faces);
            
            summaryCard.style.display = 'flex';
            
        } catch (error) {
            console.error(error);
            resultPlaceholder.style.display = 'flex';
            resultPlaceholder.innerHTML = `
                <i data-lucide="alert-triangle" class="placeholder-icon text-error animate-pulse"></i>
                <p class="text-error">Scan Failed: ${error.message}</p>
            `;
            lucide.createIcons();
            resultDisplay.style.display = 'none';
        } finally {
            scannerLine.style.display = 'none'; // Turn off scanning line
        }
    }

    function renderDetectionsList(faces) {
        detectionsList.innerHTML = '';
        if (faces.length === 0) {
            detectionsList.innerHTML = `
                <div style="font-size: 0.825rem; color: var(--text-muted); text-align: center; padding: 0.5rem 0;">
                    No faces detected in the image.
                </div>
            `;
            return;
        }

        faces.forEach(face => {
            const isUnknown = face.name === 'Unknown';
            const item = document.createElement('div');
            item.className = 'detection-item';
            
            item.innerHTML = `
                <div class="item-left">
                    <i data-lucide="${isUnknown ? 'help-circle' : 'check-circle2'}" 
                       class="item-icon ${isUnknown ? 'icon-unknown' : 'icon-known'}"></i>
                    <span>${face.name}</span>
                </div>
                <span class="confidence-badge ${isUnknown ? 'badge-unknown' : 'badge-known'}">
                    ${isUnknown ? 'No Match' : `${face.confidence}% Match`}
                </span>
            `;
            detectionsList.appendChild(item);
        });
        lucide.createIcons();
    }

    /* ─── ALERT HELPERS ─── */
    function showAlert(element, message, type) {
        element.textContent = message;
        element.className = `alert alert-${type}`;
        element.style.display = 'block';
    }

    function hideAlert(element) {
        element.style.display = 'none';
    }

    // Load registered database on boot
    loadKnownProfiles();
});
