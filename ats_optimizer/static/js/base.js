// Base JavaScript functionality
document.addEventListener('DOMContentLoaded', function () {
    // Auto-hide alerts after 5 seconds when Bootstrap JS is loaded
    if (typeof bootstrap !== 'undefined') {
        document.querySelectorAll('.alert:not(.alert-permanent)').forEach(function (alertEl) {
            setTimeout(function () {
                const instance = bootstrap.Alert.getOrCreateInstance(alertEl);
                instance.close();
            }, 5000);
        });

        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(function (tooltipEl) {
            new bootstrap.Tooltip(tooltipEl);
        });
    }

    // Smooth scrolling for in-page anchor links
    document.querySelectorAll('a[href^="#"]').forEach(function (anchor) {
        anchor.addEventListener('click', function (event) {
            const href = this.getAttribute('href');
            if (!href || href === '#') return;
            const target = document.querySelector(href);
            if (target) {
                event.preventDefault();
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });
});
