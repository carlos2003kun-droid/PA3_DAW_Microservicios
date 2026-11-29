import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, EmailStr
import mysql.connector
from mysql.connector import Error

app = FastAPI(
    title="Microservicio de Estudiantes - Universidad Tecnológica XYZ",
    description="API RESTful para la gestión académica de estudiantes",
    version="1.0.0"
)

# Modelo de validación de datos (Pydantic)
class EstudianteBase(BaseModel):
    codigo: str
    nombres: str
    apellidos: str
    correo: EmailStr
    carrera: str

class EstudianteOut(EstudianteBase):
    id: int

# Almacenamiento de respaldo en memoria (para pruebas rápidas y testing)
estudiantes_memoria = []
contador_id = 1

def obtener_conexion():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "db_estudiantes"),
            connection_timeout=2
        )
        return conn if conn.is_connected() else None
    except Error:
        return None

@app.get("/health", tags=["Estado"])
def verificar_estado():
    conn = obtener_conexion()
    modo = "MySQL (Procedimientos Almacenados)" if conn else "Memoria Local"
    if conn:
        conn.close()
    return {"servicio": "microservicio-estudiantes", "estado": "activo", "bd": modo}

# 1. LISTAR ESTUDIANTES
@app.get("/api/estudiantes", response_model=List[EstudianteOut], tags=["Estudiantes"])
def listar_estudiantes(carrera: Optional[str] = None):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_listar_estudiantes")
        resultados = []
        for res in cursor.stored_results():
            resultados = res.fetchall()
        cursor.close()
        conn.close()
        if carrera:
            resultados = [e for e in resultados if carrera.lower() in e["carrera"].lower()]
        return resultados

    if carrera:
        return [e for e in estudiantes_memoria if carrera.lower() in e["carrera"].lower()]
    return estudiantes_memoria

# 2. CONSULTAR ESTUDIANTE POR ID
@app.get("/api/estudiantes/{estudiante_id}", response_model=EstudianteOut, tags=["Estudiantes"])
def consultar_estudiante(estudiante_id: int):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_obtener_estudiante", [estudiante_id])
        dato = None
        for res in cursor.stored_results():
            dato = res.fetchone()
        cursor.close()
        conn.close()
        if not dato:
            raise HTTPException(status_code=404, detail="Estudiante no encontrado")
        return dato

    for est in estudiantes_memoria:
        if est["id"] == estudiante_id:
            return est
    raise HTTPException(status_code=404, detail="Estudiante no encontrado")

# 3. REGISTRAR ESTUDIANTE
@app.post("/api/estudiantes", response_model=EstudianteOut, status_code=status.HTTP_201_CREATED, tags=["Estudiantes"])
def registrar_estudiante(estudiante: EstudianteBase):
    global contador_id
    conn = obtener_conexion()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.callproc("sp_registrar_estudiante", [
                estudiante.codigo, estudiante.nombres, estudiante.apellidos,
                estudiante.correo, estudiante.carrera
            ])
            nuevo_id = None
            for res in cursor.stored_results():
                fila = res.fetchone()
                if fila:
                    nuevo_id = fila["id"]
            conn.commit()
            cursor.close()
            conn.close()
            return {"id": nuevo_id, **estudiante.model_dump()}
        except Error as e:
            conn.close()
            raise HTTPException(status_code=400, detail=f"Error al registrar: {e.msg}")

    if any(e["codigo"] == estudiante.codigo for e in estudiantes_memoria):
        raise HTTPException(status_code=400, detail="El código de estudiante ya existe")

    nuevo = {"id": contador_id, **estudiante.model_dump()}
    estudiantes_memoria.append(nuevo)
    contador_id += 1
    return nuevo

# 4. ACTUALIZAR ESTUDIANTE
@app.put("/api/estudiantes/{estudiante_id}", response_model=EstudianteOut, tags=["Estudiantes"])
def actualizar_estudiante(estudiante_id: int, estudiante: EstudianteBase):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_actualizar_estudiante", [
            estudiante_id, estudiante.codigo, estudiante.nombres,
            estudiante.apellidos, estudiante.correo, estudiante.carrera
        ])
        afectados = 0
        for res in cursor.stored_results():
            fila = res.fetchone()
            if fila:
                afectados = fila["afectados"]
        conn.commit()
        cursor.close()
        conn.close()
        if afectados == 0:
            raise HTTPException(status_code=404, detail="Estudiante no encontrado")
        return {"id": estudiante_id, **estudiante.model_dump()}

    for idx, est in enumerate(estudiantes_memoria):
        if est["id"] == estudiante_id:
            actualizado = {"id": estudiante_id, **estudiante.model_dump()}
            estudiantes_memoria[idx] = actualizado
            return actualizado
    raise HTTPException(status_code=404, detail="Estudiante no encontrado")

# 5. ELIMINAR ESTUDIANTE
@app.delete("/api/estudiantes/{estudiante_id}", tags=["Estudiantes"])
def eliminar_estudiante(estudiante_id: int):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_eliminar_estudiante", [estudiante_id])
        afectados = 0
        for res in cursor.stored_results():
            fila = res.fetchone()
            if fila:
                afectados = fila["afectados"]
        conn.commit()
        cursor.close()
        conn.close()
        if afectados == 0:
            raise HTTPException(status_code=404, detail="Estudiante no encontrado")
        return {"mensaje": "Estudiante eliminado correctamente", "id": estudiante_id}

    for idx, est in enumerate(estudiantes_memoria):
        if est["id"] == estudiante_id:
            estudiantes_memoria.pop(idx)
            return {"mensaje": "Estudiante eliminado correctamente", "id": estudiante_id}
    raise HTTPException(status_code=404, detail="Estudiante no encontrado")
