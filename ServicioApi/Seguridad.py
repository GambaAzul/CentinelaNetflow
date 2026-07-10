from starlette.middleware.base import BaseHTTPMiddleware

class CabecerasSeguras(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        respuesta = await call_next(request)
        respuesta.headers["Content-Security-Policy"] = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self' ws: wss:; font-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'"
        respuesta.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        respuesta.headers["Cross-Origin-Resource-Policy"] = "same-origin"
        respuesta.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=(), payment=(), usb=()"
        respuesta.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains; preload"
        respuesta.headers["X-Frame-Options"] = "DENY"
        return respuesta