# PA3_DAW_Microservicios

UNIVERSIDAD TECNOLÓGICA XYZ
FACULTAD DE INGENIERÍA
CURSO: DESARROLLO DE APLICACIONES WEB
PRODUCTO ACADÉMICO N° 03 — EVALUACIÓN PARCIAL
Título del Proyecto: Sistema Backend Basado en Microservicios para la Gestión Académica de Estudiantes y Cursos
Estudiante: Carlos Roberto Alejo Oviedo
Repositorio GitHub: 
Fecha: Noviembre 2026
1. Arquitectura del Sistema y Microservicios
Para resolver la problemática de escalabilidad y modularidad de la Universidad Tecnológica XYZ, se diseñó una solución backend bajo el patrón de arquitectura de microservicios desacoplados utilizando Python 3 y el framework FastAPI. El sistema se divide en dos servicios autónomos:
• Microservicio de Estudiantes (servicio-estudiantes, puerto 8001): Gestiona de forma independiente el ciclo de vida de la información de los alumnos, operando sobre su propia base de datos relacional (db_estudiantes).
• Microservicio de Cursos (servicio-cursos, puerto 8002): Administra el catálogo académico de asignaturas, créditos y docentes asignados, operando sobre su propia base de datos (db_cursos).
Cada microservicio es completamente independiente a nivel de código, dependencias (requirements.txt), almacenamiento y ejecución, cumpliendo con el principio de aislamiento de datos por servicio.
2. Modelo de Datos y Programación SQL
Se diseñaron dos esquemas relacionales independientes en MySQL (estudiantes.sql y cursos.sql), aplicando restricciones de integridad (PRIMARY KEY, UNIQUE, NOT NULL, CHECK) e índices (idx_estudiante_codigo, idx_estudiante_carrera, idx_curso_codigo, idx_curso_docente) para acelerar las búsquedas frecuentes.
Asimismo, toda la lógica de acceso a datos se encapsuló mediante procedimientos almacenados (sp_listar_estudiantes, sp_obtener_estudiante, sp_registrar_estudiante, sp_actualizar_estudiante, sp_eliminar_estudiante y sus equivalentes en Cursos), garantizando seguridad contra inyección SQL, reutilización de código y mejor rendimiento.
3. Diseño de APIs RESTful
Ambos servicios exponen interfaces RESTful estandarizadas que intercambian datos en formato JSON, validan los esquemas de entrada mediante Pydantic y devuelven códigos de estado HTTP semánticos (200 OK, 201 Created, 400 Bad Request, 404 Not Found):
• Endpoints de Estudiantes: GET /api/estudiantes, GET /api/estudiantes/{id}, POST /api/estudiantes, PUT /api/estudiantes/{id}, DELETE /api/estudiantes/{id} y GET /health.
• Endpoints de Cursos: GET /api/cursos, GET /api/cursos/{id}, POST /api/cursos, PUT /api/cursos/{id}, DELETE /api/cursos/{id} y GET /health.
• Documentación Interactiva: FastAPI genera automáticamente la especificación OpenAPI y la interfaz Swagger UI en la ruta /docs de cada microservicio.
4. Estrategia de Control de Versiones (Git y GitHub)
El desarrollo se gestionó mediante un flujo estructurado basado en ramas de características (feature/servicio-estudiantes, feature/servicio-cursos y docs/readme-final), integrando cada módulo hacia la rama principal (main) mediante Pull Requests revisados y fusionados en GitHub, manteniendo un historial limpio y trazable.
5. Pruebas Automatizadas (Testing)
Se implementaron suites de pruebas automatizadas con Pytest y TestClient (test_estudiantes.py y test_cursos.py) que verifican tanto el estado de salud (/health) como el flujo completo de operaciones CRUD (creación, listado, consulta por ID, actualización y eliminación) antes de integrar cambios al repositorio.
