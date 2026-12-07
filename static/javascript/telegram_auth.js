document.addEventListener('DOMContentLoaded', () => {
    const status = document.getElementById('access-status');
    const webApp = window.Telegram && window.Telegram.WebApp;
    if (!webApp || !webApp.initData) {
        return;
    }
    webApp.ready();
    fetch('/auth/telegram', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams({ init_data: webApp.initData }),
    })
        .then((response) => {
            if (response.ok) {
                window.location.reload();
                return;
            }
            if (status) status.textContent = 'Нет доступа к приложению.';
        })
        .catch(() => {
            if (status) status.textContent = 'Не удалось подключиться. Попробуйте позже.';
        });
});
