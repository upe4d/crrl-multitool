# Соцсети

Публичная страница /social/, обработчик /api/v1/social/. Примеры всех методов доступны в /social/#api. Для проверки API отправьте GET /api/v1/social/?tool=telegram&q=telegram. Результат содержит items, время UTC fetchedAt, идентификатор q и метод tool.

PHP 8.3 с DOM, cURL и proc_open. Обработчики Python устанавливаются вне публичного каталога. На Ubuntu создайте venv /opt/mt-social29, установите requirements.txt в него и положите feed.py рядом с bin. Кэш /var/cache/mt-social29 принадлежит www-data с правами 0700. Раз в час удаляйте data-* старше 60 минут. На сайте ответы используются повторно 10 минут.

Доступность зависит от площадки и конкретного поста. Для YouTube нужны открытые комментарии или доступная дорожка субтитров. Для TikTok сервис возвращает код плеера, воспроизведение зависит от разрешения автора. CSV обрабатывается в браузере через PapaParse 5.5.3 (MIT).

Поместите extra.py рядом с feed.py и установите обновлённые requirements.txt. Для Telegram передайте next_before_id как before_id следующего GET. Поле images содержит временные URL. views_count рассчитано из views и является приблизительным при views_approximate=true.
