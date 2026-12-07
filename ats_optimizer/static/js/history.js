// History page search & score filter auto-submission
document.addEventListener('DOMContentLoaded', function () {
    const filterForm = document.getElementById('historyFilterForm');
    const scoreFilter = document.getElementById('scoreFilter');
    const searchInput = document.getElementById('searchInput');

    if (!filterForm) return;

    if (scoreFilter) {
        scoreFilter.addEventListener('change', function () {
            filterForm.submit();
        });
    }

    if (searchInput) {
        let debounceTimer = null;
        searchInput.addEventListener('input', function () {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(function () {
                filterForm.submit();
            }, 450);
        });
    }
});
