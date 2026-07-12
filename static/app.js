document.addEventListener('DOMContentLoaded', () => {
    // Elements
    const dropZone = document.getElementById('drop-zone');
    const pdfInput = document.getElementById('pdf-input');
    const fileInfo = document.getElementById('file-info');
    const fileName = document.getElementById('file-name');
    const removeFileBtn = document.getElementById('remove-file');
    const dropZoneContent = document.querySelector('.drop-zone-content');
    
    const guestNameInput = document.getElementById('guest-name');
    const qtyButtons = document.querySelectorAll('.qty-btn');
    const numTagsInput = document.getElementById('num-tags');
    const thinnerToggle = document.getElementById('thinner-toggle');
    const cutLinesToggle = document.getElementById('cut-lines-toggle');
    
    const downloadBtn = document.getElementById('download-btn');
    
    const previewPlaceholder = document.getElementById('preview-placeholder');
    const previewImageContainer = document.getElementById('preview-image-container');
    const previewImg = document.getElementById('preview-img');
    const previewLoader = document.getElementById('preview-loader');
    
    let selectedFile = null;
    let previewTimeout = null;

    // --- Drag and Drop Handlers ---
    ['dragenter', 'dragover'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.add('dragover');
        }, false);
    });

    ['dragleave', 'drop'].forEach(eventName => {
        dropZone.addEventListener(eventName, (e) => {
            e.preventDefault();
            dropZone.classList.remove('dragover');
        }, false);
    });

    dropZone.addEventListener('drop', (e) => {
        const dt = e.dataTransfer;
        const files = dt.files;
        if (files.length > 0 && files[0].type === 'application/pdf') {
            handleFileSelect(files[0]);
        } else {
            alert('Please drop a valid PDF file.');
        }
    });

    pdfInput.addEventListener('change', (e) => {
        if (e.target.files.length > 0) {
            handleFileSelect(e.target.files[0]);
        }
    });

    removeFileBtn.addEventListener('click', (e) => {
        e.stopPropagation();
        resetFile();
    });

    function handleFileSelect(file) {
        selectedFile = file;
        fileName.textContent = file.name;
        dropZoneContent.classList.add('hidden');
        fileInfo.classList.remove('hidden');
        
        // Enable download button
        downloadBtn.classList.remove('disabled');
        downloadBtn.disabled = false;
        
        // Trigger live preview
        updatePreview();
    }

    function resetFile() {
        selectedFile = null;
        pdfInput.value = '';
        dropZoneContent.classList.remove('hidden');
        fileInfo.classList.add('hidden');
        
        // Disable download button
        downloadBtn.classList.add('disabled');
        downloadBtn.disabled = true;
        
        // Reset preview state
        previewPlaceholder.classList.remove('hidden');
        previewImageContainer.classList.add('hidden');
        previewImg.src = '';
    }

    // --- Quantity Button Selectors ---
    qtyButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            qtyButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            
            const value = btn.getAttribute('data-value');
            numTagsInput.value = value;
            
            // Auto-check "Make Thinner" if 5 or 6 tags are selected, for optimal layout
            if (parseInt(value) >= 5) {
                thinnerToggle.checked = true;
            } else {
                thinnerToggle.checked = false;
            }
            
            triggerDelayedPreview();
        });
    });

    // --- Input Change Event Listeners ---
    guestNameInput.addEventListener('input', () => {
        // Automatically convert input text to uppercase visually/conceptually
        triggerDelayedPreview();
    });
    
    thinnerToggle.addEventListener('change', () => {
        triggerDelayedPreview();
    });
    
    cutLinesToggle.addEventListener('change', () => {
        triggerDelayedPreview();
    });

    // Debounce preview rendering to prevent flooding requests while typing
    function triggerDelayedPreview() {
        if (!selectedFile) return;
        clearTimeout(previewTimeout);
        previewTimeout = setTimeout(updatePreview, 500); // 500ms debounce
    }

    // --- API Interactions ---
    function updatePreview() {
        if (!selectedFile) return;

        // Show loading screen over preview
        previewLoader.classList.remove('hidden');

        const formData = new FormData();
        formData.append('pdf', selectedFile);
        formData.append('guest_name', guestNameInput.value);
        formData.append('num_tags', numTagsInput.value);
        formData.append('thinner', thinnerToggle.checked);
        formData.append('cut_lines', cutLinesToggle.checked);

        fetch('/api/preview', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(data => {
                    throw new Error(data.error || 'Failed to generate preview.');
                });
            }
            return response.json();
        })
        .then(data => {
            if (data.image) {
                previewImg.src = `data:image/png;base64,${data.image}`;
                previewPlaceholder.classList.add('hidden');
                previewImageContainer.classList.remove('hidden');
            }
        })
        .catch(err => {
            console.error(err);
            alert(`Error generating preview: ${err.message}`);
        })
        .finally(() => {
            previewLoader.classList.add('hidden');
        });
    }

    // --- Download PDF Action ---
    downloadBtn.addEventListener('click', () => {
        if (!selectedFile) return;

        const originalText = downloadBtn.querySelector('.btn-text').textContent;
        const spinner = downloadBtn.querySelector('.btn-spinner');
        
        // Show button loading state
        downloadBtn.disabled = true;
        downloadBtn.classList.add('disabled');
        downloadBtn.querySelector('.btn-text').textContent = "Generating PDF...";
        spinner.classList.remove('hidden');

        const formData = new FormData();
        formData.append('pdf', selectedFile);
        formData.append('guest_name', guestNameInput.value);
        formData.append('num_tags', numTagsInput.value);
        formData.append('thinner', thinnerToggle.checked);
        formData.append('cut_lines', cutLinesToggle.checked);

        fetch('/api/generate', {
            method: 'POST',
            body: formData
        })
        .then(response => {
            if (!response.ok) {
                return response.json().then(data => {
                    throw new Error(data.error || 'Failed to generate PDF.');
                });
            }
            return response.blob();
        })
        .then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            
            // Format download file name
            const cleanedName = guestNameInput.value.trim().toUpperCase().replace(/[^A-Z0-9]/g, '_');
            const fileNameSuffix = cleanedName ? `_${cleanedName}` : '';
            a.download = `duplicated_luggage_tags${fileNameSuffix}.pdf`;
            
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
        })
        .catch(err => {
            console.error(err);
            alert(`Error: ${err.message}`);
        })
        .finally(() => {
            // Restore button state
            downloadBtn.disabled = false;
            downloadBtn.classList.remove('disabled');
            downloadBtn.querySelector('.btn-text').textContent = originalText;
            spinner.classList.add('hidden');
        });
    });
});
