. "$PSScriptRoot/github-session.ps1"
$owner = 'TomiCaratti13'
$people = @{tomas='TomiCaratti13'; felipe='felipemorarodrigo11-web'}
$tasks = @(
 @{repo='platform'; title='[F1 · Tomás] Validar contratos v1 y congelar la integración inicial'; who='tomas'; phase=1; checks=@('Revisar docs/contracts.md y preservar text plano de etapa 1.','Verificar content Markdown y page_count de /extract con PDF real.','Acordar contratos mediante PR y revisión de Felipe; registrar dudas resueltas.')},
 @{repo='platform'; title='[F1 · Tomás] Repetir puesta en marcha y CRUD desde un clon limpio'; who='tomas'; phase=1; checks=@('Clonar platform y ejecutar setup en otra carpeta.','Levantar con docker compose up --build.','Demostrar alta, lista, detalle, PUT, DELETE, duplicado y reinicio persistente.','Adjuntar evidencia y commits de los cinco repos; revisar límites CPU/RAM.')},
 @{repo='platform'; title='[F1 · Tomás] Incorporar dataset oficial y registrar baseline comparable'; who='tomas'; phase=1; checks=@('Obtener los cuatro PDF oficiales de la cátedra; registrar SHA-256, tamaño y páginas.','Ejecutar k6 y Vegeta con una y cinco réplicas bajo los límites del TP.','Guardar resultados crudos, entorno, tasas de HTTP 200 y percentiles.','Repetir mediciones y abrir PR con baseline; no publicar documentos sin permiso.')},
 @{repo='platform'; title='[F1 · Tomás] Habilitar trabajo paralelo con Felipe'; who='tomas'; phase=1; checks=@('Felipe acepta invitaciones de repos y acceso del Project.','Revisar juntos contratos y baseline de las tres tareas anteriores.','Cada integrante clona sus repos, ejecuta CI local y toma la primera issue F2.','Acordar revisión cruzada de PRs y registrar checkpoint en esta issue.')},
 @{repo='extract'; title='[F2 · Tomás] Ampliar regresiones PDF y calidad de Markdown'; who='tomas'; phase=2; checks=@('Pruebas con texto real multipágina, PDF vacío/cifrado/corrupto, Unicode y límite exacto.','Verificar multipart fragmentado, archivos múltiples y ausencia de temporales.','Definir y comprobar Markdown básico, preservación de texto y page_count.','Agregar test rojo antes de cada corrección y documentarlo en el PR.')},
 @{repo='extract'; title='[F2 · Tomás] Optimizar admisión y concurrencia con mediciones'; who='tomas'; phase=2; checks=@('Comparar MAX_INFLIGHT 1, 2 y 4 con una y cinco réplicas.','Medir RAM, CPU, 200/s, errores, p95 y p99, sin contar rechazos como éxitos.','Controlar OOM y cancelación; verificar un contexto MuPDF independiente por solicitud.','Seleccionar configuración con evidencia repetible, manteniendo límites y no más de cinco réplicas.')},
 @{repo='ingest'; title='[F2 · Tomás] Cubrir fallas entre servicios y escrituras inciertas'; who='tomas'; phase=2; checks=@('Tests para timeout 504, dependencia caída 502 y contratos inválidos.','Propagar duplicados y saturación con Retry-After; conservar original si PUT falla.','Definir idempotencia/reintentos sin repetir ciegamente escrituras.','Registrar correlation ID de extremo a extremo sin guardar el PDF.')},
 @{repo='documents'; title='[F2 · Felipe] Migrar regresiones de persistencia y concurrencia'; who='felipe'; phase=2; checks=@('Migrar tests de etapa 1 para checksum único, actualizaciones y fechas.','Verificar múltiples instancias/procesos, locks agotados y reapertura de TinyDB.','Mantener API interna JSON y una réplica con volumen local.','Adjuntar resultados y solicitar revisión de Tomás.')},
 @{repo='documents'; title='[F2 · Felipe] Mejorar consulta de documentos sin romper contrato'; who='felipe'; phase=2; checks=@('Acordar paginación y búsqueda con frontend mediante contratos v1.','Agregar validación y tests de entradas y documentos inexistentes.','Conservar compatibilidad o versionar el contrato de forma explícita.','Demostrar lectura después de recrear contenedor con el mismo volumen.')},
 @{repo='web'; title='[F2 · Felipe] Pulir biblioteca, estados de error y accesibilidad'; who='felipe'; phase=2; checks=@('Diseño usable en escritorio y móvil, navegación por teclado y foco visible.','Estados de carga/vacío y errores 400/409/413/503 claros, evitando doble envío.','Seleccionar/reemplazar/eliminar documentos con confirmación y feedback.','Pruebas de componentes e interacción; adjuntar capturas de los flujos.')},
 @{repo='web'; title='[F2 · Felipe] Mejorar laboratorio Markdown y evidencia de demo'; who='felipe'; phase=2; checks=@('Comparar texto y Markdown con conteo de páginas, sin renderizar HTML crudo.','Agregar copiar/descargar Markdown y mensajes para PDF sin texto.','Demostrar flujo integrado contra servicios reales, sin mocks en la demo.','Pruebas de renderizado y errores; revisión cruzada de Tomás.')},
 @{repo='platform'; title='[F2 · Tomás] Automatizar ensayos y generar resultados comparables'; who='tomas'; phase=2; checks=@('Scripts validan dataset, config, réplicas y límites antes de medir.','Registrar commits exactos y hashes del dataset en cada ejecución.','Exportar métricas k6/Vegeta y recursos; repetir tres veces por configuración.','Documentar comparación con referencia de cátedra y separar offered/completed/200.')},
 @{repo='platform'; title='[F2 · Felipe] Documentar arquitectura, decisiones y guía de ejecución'; who='felipe'; phase=2; checks=@('Diagrama de servicios, responsabilidades, flujos y límites de TinyDB.','ADRs breves: separación, Go/MuPDF, backpressure y límites del Markdown.','Guía desde clon limpio para Windows y Linux, variables y errores frecuentes.','Cruzar cada criterio de la consigna con código, prueba o evidencia.')},
 @{repo='platform'; title='[F3 · Ambos] Integración final, informe y defensa del TP'; who='tomas'; phase=3; checks=@('Felipe revisa e integra sus PRs F2; Tomás revisa e integra los suyos con revisión cruzada.','Ejecutar CI integrada, smoke y los ensayos oficiales sobre commits de entrega.','Completar informe con resultados reales, investigación, límites y conclusiones.','Ensayar defensa: arquitectura, TDD, Twelve-Factor, saturación, demo y preguntas del profesor.')},
 @{repo='platform'; title='[Base] Publicar repos, código inicial y organización del equipo'; who='tomas'; phase=0; checks=@('Cinco repos públicos con invitación de escritura a Felipe.','Estructura inicial con Dockerfiles, lockfiles, CI y contratos.','Tablero enlazado, issues con aceptación, fases y responsables.','Registrar pruebas realizadas y límites pendientes; no confundir base con TP final.')}
)

$labels = @(
 @{name='tp-carga';color='1D76DB';description='Consigna TP carga y estrés'},
 @{name='fase:1-fundaciones';color='B60205';description='Primero Tomás; habilita trabajo paralelo'},
 @{name='fase:2-paralelo';color='0E8A16';description='Trabajo paralelo después del checkpoint F1'},
 @{name='fase:3-entrega';color='5319E7';description='Integración y defensa conjunta'},
 @{name='base-inicial';color='CCCCCC';description='Preparación inicial de repos y estructura'},
 @{name='owner:tomas';color='0052CC';description='Responsable Tomás'},
 @{name='owner:felipe';color='FBCA04';description='Responsable propuesto Felipe; confirmar invitación'}
)
foreach($repo in @('extract','ingest','documents','web','platform')) {
 foreach($label in $labels) {
  gh label create $label.name --repo "$owner/dds-pdf-$repo" --color $label.color --description $label.description --force
  Assert-Gh
 }
}
$outputFile = "$PSScriptRoot/issues.json"
$created = @()
if(Test-Path -LiteralPath $outputFile){$created=@(Get-Content -Raw $outputFile | ConvertFrom-Json)}
foreach($task in $tasks) {
 if($created.title -contains $task.title){continue}
 $phaseLabel = switch($task.phase){0{'base-inicial'}1{'fase:1-fundaciones'}2{'fase:2-paralelo'}3{'fase:3-entrega'}}
 $dependency = if($task.phase -eq 2){'Comenzar después del checkpoint F1 de platform. Las mejoras internas pueden prepararse en una rama sin romper contratos.'}elseif($task.phase -eq 3){'Depende de la integración y validación de las tareas F2 de ambos integrantes.'}elseif($task.phase -eq 1){'Ejecutar en orden dentro de F1: contratos → clon limpio → baseline → habilitación de paralelo.'}else{'Registro explícito de la base preparada con asistencia de IA; no acredita planificación o TDD previos.'}
 $body = "## Responsable`n$($people[$task.who])" + $(if($task.phase -eq 3){' + felipemorarodrigo11-web (revisión y defensa conjunta)'}else{''}) + "`n`n## Dependencias`n$dependency`n`n## Criterios de aceptación`n" + (($task.checks | ForEach-Object {"- [ ] $_"}) -join "`n") + "`n`n## Entrega`nPR pequeño con pruebas, evidencia real y revisión del otro integrante. Actualizar estado del tablero. No cerrar sólo por tener código.`n`n[Proyecto PDF Lab](https://github.com/users/TomiCaratti13/projects/3) · [Contratos y guía](https://github.com/TomiCaratti13/dds-pdf-platform)"
 $payload=@{title=$task.title;body=$body;labels=@('tp-carga',$phaseLabel,"owner:$($task.who)");assignees=@('TomiCaratti13')}
 if($task.who -eq 'felipe'){$payload.Remove('assignees')}
 $bodyFile = "$PSScriptRoot/issue-payload.json"
 $payload | ConvertTo-Json -Depth 8 | Set-Content -Encoding utf8 $bodyFile
 $result = gh api -X POST "repos/$owner/dds-pdf-$($task.repo)/issues" --input $bodyFile | ConvertFrom-Json
 Assert-Gh
 if($task.who -eq 'felipe') {
  $assignPayload=@{assignees=@($people.felipe)} | ConvertTo-Json
  $assignPayload | Set-Content -Encoding utf8 "$PSScriptRoot/assignment.json"
  $assignmentResult = gh api -X POST "repos/$owner/dds-pdf-$($task.repo)/issues/$($result.number)/assignees" --input "$PSScriptRoot/assignment.json" 2>$null
  if($LASTEXITCODE -ne 0){Write-Output 'Asignación de Felipe pendiente de aceptar invitación; queda responsable en etiqueta y cuerpo.'}
 }
 $created += [pscustomobject]@{repo=$task.repo;number=$result.number;title=$task.title;url=$result.html_url;owner=$people[$task.who];phase=$task.phase}
 $created | ConvertTo-Json -Depth 8 | Set-Content -Encoding utf8 $outputFile
 Write-Output $result.html_url
}
