// Results page score animation and click-to-copy keyword tags
document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.progress-bar').forEach(function (bar) {
        const targetWidth = bar.dataset.width ? `${bar.dataset.width}%` : bar.style.width;
        bar.style.width = '0%';
        setTimeout(function () {
            bar.style.width = targetWidth;
        }, 150);
    });

    document.querySelectorAll('[data-score]').forEach(function (element) {
        const targetScore = parseFloat(element.dataset.score);
        if (!Number.isNaN(targetScore)) {
            animateNumber(element, 0, targetScore, 900);
        }
    });

    function animateNumber(element, start, end, duration) {
        const startTime = performance.now();

        function update(currentTime) {
            const elapsed = currentTime - startTime;
            const progress = Math.min(elapsed / duration, 1);
            const current = start + (end - start) * (1 - Math.pow(1 - progress, 4));
            element.textContent = `${current.toFixed(1)}%`;

            if (progress < 1) {
                requestAnimationFrame(update);
            }
        }

        requestAnimationFrame(update);
    }

    document.querySelectorAll('.keyword-tag').forEach(function (tag) {
        tag.style.cursor = 'pointer';
        tag.title = 'Click to copy';

        tag.addEventListener('click', function () {
            const text = this.textContent.trim();
            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(text).then(function () {
                    showToast(`Copied "${text}" to clipboard`);
                }).catch(function () {
                    showToast(`Selected "${text}"`);
                });
            }
        });
    });

    function showToast(message) {
        const toast = document.createElement('div');
        toast.textContent = message;
        toast.style.cssText = [
            'position: fixed',
            'top: 20px',
            'right: 20px',
            'background: #28a745',
            'color: #ffffff',
            'padding: 0.75rem 1rem',
            'border-radius: 0.5rem',
            'z-index: 9999',
            'opacity: 0',
            'transform: translateY(-12px)',
            'transition: all 0.25s ease',
        ].join(';');

        document.body.appendChild(toast);
        requestAnimationFrame(function () {
            toast.style.opacity = '1';
            toast.style.transform = 'translateY(0)';
        });

        setTimeout(function () {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-12px)';
            setTimeout(function () {
                toast.remove();
            }, 250);
        }, 2500);
    }
});
