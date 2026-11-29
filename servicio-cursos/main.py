import os
from typing import List, Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
import mysql.connector
from mysql.connector import Error

app = FastAPI(
    title="Microservicio de Cursos - Universidad Tecnológica XYZ",
    description="API RESTful para la gestión académica de cursos",
    version="1.0.0"
)

class CursoBase(BaseModel):
    codigo: str
    nombre: str
    creditos: int = Field(..., gt=0, description="Los créditos deben ser mayores a 0")
    docente: str

class CursoOut(CursoBase):
    id: int

cursos_memoria = []
contador_id = 1

def obtener_conexion():
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "db_cursos"),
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
    return {"servicio": "microservicio-cursos", "estado": "activo", "bd": modo}

# 1. LISTAR CURSOS
@app.get("/api/cursos", response_model=List[CursoOut], tags=["Cursos"])
def listar_cursos(docente: Optional[str] = None):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_listar_cursos")
        resultados = []
        for res in cursor.stored_results():
            resultados = res.fetchall()
        cursor.close()
        conn.close()
        if docente:
            resultados = [c for c in resultados if docente.lower() in c["docente"].lower()]
        return resultados

    if docente:
        return [c for c in cursos_memoria if docente.lower() in c["docente"].lower()]
    return cursos_memoria

# 2. CONSULTAR CURSO POR ID
@app.get("/api/cursos/{curso_id}", response_model=CursoOut, tags=["Cursos"])
def consultar_curso(curso_id: int):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_obtener_curso", [curso_id])
        dato = None
        for res in cursor.stored_results():
            dato = res.fetchone()
        cursor.close()
        conn.close()
        if not dato:
            raise HTTPException(status_code=404, detail="Curso no encontrado")
        return dato

    for curso in cursos_memoria:
        if curso["id"] == curso_id:
            return curso
    raise HTTPException(status_code=404, detail="Curso no encontrado")

# 3. REGISTRAR CURSO
@app.post("/api/cursos", response_model=CursoOut, status_code=status.HTTP_201_CREATED, tags=["Cursos"])
def registrar_curso(curso: CursoBase):
    global contador_id
    conn = obtener_conexion()
    if conn:
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.callproc("sp_registrar_curso", [
                curso.codigo, curso.nombre, curso.creditos, curso.docente
            ])
            nuevo_id = None
            for res in cursor.stored_results():
                fila = res.fetchone()
                if fila:
                    nuevo_id = fila["id"]
            conn.commit()
            cursor.close()
            conn.close()
            return {"id": nuevo_id, **curso.model_dump()}
        except Error as e:
            conn.close()
            raise HTTPException(status_code=400, detail=f"Error al registrar: {e.msg}")

    if any(c["codigo"] == curso.codigo for c in cursos_memoria):
        raise HTTPException(status_code=400, detail="El código del curso ya existe")

    nuevo = {"id": contador_id, **curso.model_dump()}
    cursos_memoria.append(nuevo)
    contador_id += 1
    return nuevo

# 4. ACTUALIZAR CURSO
@app.put("/api/cursos/{curso_id}", response_model=CursoOut, tags=["Cursos"])
def actualizar_curso(curso_id: int, curso: CursoBase):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_actualizar_curso", [
            curso_id, curso.codigo, curso.nombre, curso.creditos, curso.docente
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
            raise HTTPException(status_code=404, detail="Curso no encontrado")
        return {"id": curso_id, **curso.model_dump()}

    for idx, c in enumerate(cursos_memoria):
        if c["id"] == curso_id:
            actualizado = {"id": curso_id, **curso.model_dump()}
            cursos_memoria[idx] = actualizado
            return actualizado
    raise HTTPException(status_code=404, detail="Curso no encontrado")

# 5. ELIMINAR CURSO
@app.delete("/api/cursos/{curso_id}", tags=["Cursos"])
def eliminar_curso(curso_id: int):
    conn = obtener_conexion()
    if conn:
        cursor = conn.cursor(dictionary=True)
        cursor.callproc("sp_eliminar_curso", [curso_id])
        afectados = 0
        for res in cursor.stored_results():
            fila = res.fetchone()
            if fila:
                afectados = fila["afectados"]
        conn.commit()
        cursor.close()
        conn.close()
        if afectados == 0:
            raise HTTPException(status_code=404, detail="Curso no encontrado")
        return {"mensaje": "Curso eliminado correctamente", "id": curso_id}

    for idx, c in enumerate(cursos_memoria):
        if c["id"] == curso_id:
            cursos_memoria.pop(idx)
            return {"mensaje": "Curso eliminado correctamente", "id": curso_id}
    raise HTTPException(status_code=404, detail="Curso no encontrado")
