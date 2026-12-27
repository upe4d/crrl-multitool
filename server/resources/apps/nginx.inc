# Вход через общий PHP-сеанс. Служебная проверка недоступна снаружи.
 location = /sso {
  include fastcgi_params;
  fastcgi_param SCRIPT_FILENAME /opt/multitool-app-sso/bridge.php;
  fastcgi_param HTTPS on;
  fastcgi_pass unix:/run/php/php8.3-fpm.sock;
 }
 location = /_notes_check {
  internal;
  include fastcgi_params;
  fastcgi_param SCRIPT_FILENAME /opt/multitool-app-sso/bridge.php;
  fastcgi_param HTTP_AUTHORIZATION $http_authorization;
  fastcgi_param NOTES_CHECK 1;
  fastcgi_param HTTPS on;
  fastcgi_pass_request_body off;
  fastcgi_param CONTENT_LENGTH "";
  fastcgi_pass unix:/run/php/php8.3-fpm.sock;
 }

 location = /session-check {
  include fastcgi_params;
  fastcgi_param SCRIPT_FILENAME /opt/multitool-app-sso/bridge.php;
  fastcgi_param HTTP_AUTHORIZATION $http_authorization;
  fastcgi_param NOTES_CHECK 1;
  fastcgi_param HTTPS on;
  fastcgi_pass unix:/run/php/php8.3-fpm.sock;
 }
 location = /guard.js {
  root /opt/multitool-app-sso;
  default_type application/javascript;
 }
