# Личные профили

PHP 8.3 и nginx используют общий сеанс Мультитула. В оба server-блока (19445 и 19446) включён nginx.inc из /opt/multitool-app-sso. В location / включены auth_request /_notes_check, перенаправление ошибки проверки 401 на /sso и подключение guard.js через sub_filter перед закрытием head.

В /var/lib/multitool-accounts хранятся apps.key (48 случайных байт) и job.json с полями username, password администратора JobOps. Права 0600, владелец www-data. Ключ нужно сохранять вместе с резервной копией аккаунтов. Замена ключа изменит соответствия профилей.

TREK использует сокет systemd mt-trek.socket и обработчик mt-trek@.service. Перед обновлением проверить путь к базе, UID 1000, таблицу users и формат cookie. Существующие записи не меняются. Отдельные старые аккаунты приложений автоматически не объединяются.

# OpenBB

В окружении /opt/mt-openbb27 установлены openbb-core, openbb-equity, openbb-yfinance. Cron каждые четыре часа запускает quotes.py с правами nobody и HOME=/var/lib/mt-quotes. В этом каталоге хранится публичный кэш цен prices.json.
