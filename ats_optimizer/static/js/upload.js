// Upload page drag-and-drop, safe file preview, and submit spinner
document.addEventListener('DOMContentLoaded', function () {
    const fileInput = document.querySelector('input[type="file"]');
    const uploadArea = document.getElementById('uploadArea');
    const filePreview = document.getElementById('filePreview');
    const fileNameEl = document.getElementById('fileName');
    const fileSizeEl = document.getElementById('fileSize');
    const fileTypeEl = document.getElementById('fileType');
    const uploadIcon = document.getElementById('uploadIcon');
    const uploadPrompt = document.getElementById('uploadPrompt');
    const submitBtn = document.querySelector('button[type="submit"]');

    if (!fileInput || !uploadArea) return;

    fileInput.addEventListener('change', function (event) {
        const selectedFile = event.target.files && event.target.files[0];
        if (selectedFile) {
            updateUploadState(selectedFile);
        }
    });

    uploadArea.addEventListener('dragover', function (event) {
        event.preventDefault();
        uploadArea.classList.add('dragover');
    });

    uploadArea.addEventListener('dragleave', function (event) {
        event.preventDefault();
        uploadArea.classList.remove('dragover');
    });

    uploadArea.addEventListener('drop', function (event) {
        event.preventDefault();
        uploadArea.classList.remove('dragover');

        const files = event.dataTransfer && event.dataTransfer.files;
        if (files && files.length > 0) {
            fileInput.files = files;
            updateUploadState(files[0]);
        }
    });

    function updateUploadState(file) {
        uploadArea.classList.add('has-file');
        if (uploadIcon) {
            uploadIcon.className = 'bi bi-check-circle display-4 text-success mb-3';
        }
        if (uploadPrompt) {
            uploadPrompt.textContent = `${file.name} (${formatFileSize(file.size)})`;
        }
        if (filePreview) {
            if (fileNameEl) fileNameEl.textContent = file.name;
            if (fileSizeEl) fileSizeEl.textContent = formatFileSize(file.size);
            if (fileTypeEl) fileTypeEl.textContent = file.type || getExtensionLabel(file.name);
            filePreview.style.display = 'block';
        }
    }

    function getExtensionLabel(name) {
        const parts = name.split('.');
        return parts.length > 1 ? parts.pop().toUpperCase() : 'File';
    }

    function formatFileSize(bytes) {
        if (!bytes) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const index = Math.floor(Math.log(bytes) / Math.log(k));
        return `${parseFloat((bytes / Math.pow(k, index)).toFixed(2))} ${sizes[index]}`;
    }

    if (submitBtn) {
        const form = submitBtn.closest('form');
        if (form) {
            form.addEventListener('submit', function () {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<span class="loading-spinner me-2" aria-hidden="true"></span>Analyzing...';
            });
        }
    }
});
