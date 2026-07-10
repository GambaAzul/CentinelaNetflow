from pydantic import BaseModel, Field

class PrediccionEntrada(BaseModel):
    puertoDestino: int = Field(default=443)
    protocolo: int = Field(default=6)
    duracionMs: int = Field(default=8200)
    bytesEntrada: int = Field(default=92000)
    bytesSalida: int = Field(default=4500)
    paquetesEntrada: int = Field(default=180)
    paquetesSalida: int = Field(default=24)

class IngestaSintetica(BaseModel):
    nivel: str = Field(default="mixto")
    cantidad: int = Field(default=1)

class AccionDefensiva(BaseModel):
    flujoId: int
    accion: str