// Завершаем показ прежнего профиля при смене аккаунта в другой вкладке.
(() => {
  const profile = localStorage.getItem('multitool-profile');
  if (!profile) return;
  let checking = false;
  function leave() {
    document.documentElement.hidden = true;
    location.replace('/sso');
  }
  async function check() {
    if (checking || document.hidden) return;
    if (localStorage.getItem('multitool-profile') !== profile) return leave();
    checking = true;
    try {
      const result = await fetch('/session-check', {cache:'no-store'});
      if (result.status === 401) leave();
    } catch { /* При восстановлении сети повторяем проверку. */ }
    finally { checking = false; }
  }
  addEventListener('storage', event => {
    if (event.key === 'multitool-profile' && event.newValue !== profile) leave();
  });
  addEventListener('pageshow', check);
  addEventListener('focus', check);
  document.addEventListener('visibilitychange', check);
  setInterval(check, 15000);
})();
