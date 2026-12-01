# Desarrollo de Software (diagrama: The twelve-factor app + microservicios)

Diagrama que relaciona la metodología **The twelve-factor app** con una arquitectura de microservicios, patrones de diseño, resiliencia y observabilidad.

## Los 12 factores (numerados en el diagrama)

1. **Código base:** control de versiones y múltiples despliegues (Flujo de trabajo en GitLab / GitHub).
2. **Dependencias:** `pom.xml`, `requirements.txt`, `package.json`.
3. **Configuraciones:** variables de entorno.
4. **Backing services:** tratar servicios como recursos conectables (bases de datos, etc.).
5. **Construir, desplegar, ejecutar procesos:** separar la etapa de construcción de la etapa de ejecución (CI/CD).
6. **Procesos:** procesos sin estado (stateless).
7. **Asignación de puertos:** ej. Port 5000, Port 8080, Port 3000.
8. **Concurrencia:** escalar mediante el modelo de procesos.
9. **Desechabilidad:** resiliencia, sistema más robusto.
10. **Paridad en desarrollo y producción:** desarrollo y producción tan parecidos como sea posible (CI/CD).
11. **Historiales (logs):** observabilidad: logs, métricas, trace.
12. **Administración de procesos:** transmisión de eventos.

## Flujo de la arquitectura del diagrama

- **Aplicación** (código) → repositorio con flujo de trabajo (GitLab, GitHub) → **CI/CD** (factores 5 y 10) → **Servicios en la nube** (Azure, AWS, Google; imágenes de Docker).
- La aplicación también se empaqueta con **Docker**.
- **Usuario** → **APP GUI** → **Microservicios**:
  - **API Gateway** (Traefik) (factores 6 y 7) enruta a varios microservicios.
  - Los microservicios comparten/usan **Database** (factor 4: backing services).

## Bloques inferiores

- **Desarrollo de Software:** DRY, KISS, YAGNI, S.O.L.I.D. → **Patrones de diseño** (factores 2 y 3).
- **Microservicios — Patrones de microservicios** (factor 12): Circuit Breaker, Saga, Database per Service, Orquestación / Coreografía, Retry, etc.
- **Observabilidad** y **Resiliencia** (factores 9 y 11).
