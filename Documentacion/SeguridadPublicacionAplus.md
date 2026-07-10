El proyecto incluye cabeceras de seguridad desde FastAPI y una configuración adicional "vercel.json" para despliegues estáticos o frontales compatibles con Vercel. También se incluye "Despliegue/nginx.conf" para publicar detrás de un proxy.

Cabeceras

- Content Security Policy con "default-src "none" ".
- Bloqueo de JavaScript inline y "eval" al no usar "unsafe-inline" ni "unsafe-eval".
- frame-ancestors "none" y "X-Frame-Options: DENY" contra clickjacking.
- X-Content-Type-Options: nosniff".
- Referrer-Policy: strict-origin-when-cross-origin".
- Cross-Origin-Resource-Policy: same-origin.
- Permissions-Policy restrictiva.
- Strict-Transport-Security para despliegues con HTTPS.