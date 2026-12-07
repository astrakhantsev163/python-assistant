document.addEventListener('DOMContentLoaded', function () {
    const modal = document.getElementById('weather-modal');
    const openButton = document.getElementById('weather-open');
    if (!modal || !openButton) {
        return;
    }

    const citySelect = document.getElementById('weather-city');
    const WEATHER_HASH = '#weather';

    function openModal() {
        modal.style.display = 'block';
    }

    function closeModal() {
        modal.style.display = 'none';
    }

    openButton.addEventListener('click', openModal);

    modal.querySelectorAll('.close').forEach(function (element) {
        element.addEventListener('click', closeModal);
    });

    modal.addEventListener('click', function (event) {
        if (event.target === modal) {
            closeModal();
        }
    });

    document.addEventListener('keydown', function (event) {
        if (event.key === 'Escape') {
            closeModal();
        }
    });

    if (citySelect) {
        citySelect.addEventListener('change', function () {
            document.cookie = 'selected_city=' + citySelect.value + '; path=/; max-age=31536000';
            location.hash = WEATHER_HASH;
            location.reload();
        });
    }

    if (location.hash === WEATHER_HASH) {
        history.replaceState(null, '', location.pathname + location.search);
        openModal();
    }
});
