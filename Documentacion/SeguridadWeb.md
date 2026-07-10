El proyecto está preparado para auditorías de cabeceras con una política estricta:

- Content Security Policy sin scripts externos.
- Sin JavaScript inline.
- Sin estilos inline.
- X Content Type Options en nosniff.
- X Frame Options DENY.
- Frame ancestors none.
- Referrer Policy strict origin when cross origin.
- Cross Origin Resource Policy same origin.
- HSTS con preload para despliegue bajo HTTPS.

En localhost algunos analizadores no otorgan HSTS completo porque no existe HTTPS real. En despliegue con HTTPS sí queda la cabecera enviada, así que normal.