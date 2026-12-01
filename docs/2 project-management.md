# Gestión de la etapa 1

## Seguimiento

- [GitHub Projects: Etapa 1 - Gestión de documentos PDF](https://github.com/users/TomiCaratti13/projects/2).
- [Milestone e issues](https://github.com/felipemorarodrigo11-web/proyecto-software/milestone/1).
- [Verificación técnica y demostración](etapa-1-verificacion.md).

El proyecto pertenece a `TomiCaratti13`, usa este repositorio como predeterminado
y contiene las issues #2–#9. Es privado: Tomás lo administra y Felipe
(`felipemorarodrigo11-web`) tiene acceso de escritura. Para compartirlo con
docentes, el administrador debe darles acceso según lo acordado por el equipo.

Los estados son **Pendiente**, **En curso**, **En revisión** y **Terminado**.
Una issue cerrada debe incluir criterios y evidencia verificable. El estado
Terminado se sincroniza al cerrar issues con el workflow del proyecto.
Tomás queda como responsable del seguimiento y del cierre técnico de #8 y #9.
El tablero no atribuye a Felipe tareas o revisiones que no confirmó.

Las issues #2–#7 son registros retrospectivos de implementación y verificación.
#8 registra la organización del tablero y #9 la aceptación técnica y preparación
de la demostración solicitadas por el usuario. La revisión conjunta y la
evaluación docente no se acreditan mediante un cierre automático.

## Flujo TDD para cambios posteriores

1. Definir un criterio de aceptación en una issue y asignar responsable.
2. Escribir la prueba y comprobar que falla por el motivo esperado.
3. Implementar lo mínimo para que pase.
4. Refactorizar y ejecutar la suite completa.
5. Vincular prueba, cambio y resultado de CI a la issue/PR.

Regresiones de la corrección b4fc7ec que fallaron antes de la implementación:
separación del texto entre páginas, ausencia de temporales en POST y PUT,
rechazo de múltiples archivos, escrituras concurrentes, vistas obsoletas entre
repositorios y protección de duplicados en el método público `create`.
La primera ejecución produjo 7 fallos y 3 aciertos; la suite final tiene 42 casos.
Esta evidencia aplica a esa corrección y no acredita TDD de todo el historial.
