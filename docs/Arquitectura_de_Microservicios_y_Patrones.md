Arquitectura de los microservicios




1. Clientes
La arquitectura comienza con diferentes tipos de clientes, desde diferentes dispositivos
que intentan realizar diversas solicitudes de gestión.
2. Identity Providers
Estas solicitudes de los clientes se pasan a proveedores que autentican dichas solicitudes
y se comunican al API Gateway. A continuación, las solicitudes son enviadas a los
microservicios internos a través de un API Gateway bien definida.



3. API Gateway
Dado que los clientes no llaman directamente a los microservicios, el API Gateway actúa
como punto de entrada para que los clientes reenvíen las solicitudes a los microservicios
adecuados.

Las ventajas de utilizar un API Gateway son:
   ●​ Todos los microservicios pueden ser actualizados sin que los clientes lo sepan.
   ●​ Los servicios también pueden utilizar protocolos de mensajería que no son
      compatibles con la web.
   ●​ La pasarela de la API puede realizar funciones transversales como proporcionar
      seguridad, equilibrar la carga, etc.

Tras recibir las peticiones de los clientes, la arquitectura interna consiste en
microservicios que se comunican entre sí a través de mensajes para gestionar las
peticiones de los clientes.



4. Formato en la comunicación (Messaging Formats)
Existen dos tipos de mensajes a través de los cuales se comunican:
   ●​ Mensajes Síncronos: En la situación en la que los clientes esperan las respuestas
      de un servicio, los microservicios normalmente tienden a utilizar REST ya que se
      basa en un cliente-servidor sin estado y con el protocolo HTTP donde cada una de
      las funcionalidades se representa con un recurso para realizar las operaciones.

   ●​ Mensajes asíncronos: En la situación en la que los clientes no esperan las
      respuestas de un servicio, los Microservicios suelen tender a utilizar protocolos
      como AMQP, STOMP, MQTT.


Advanced Message Queuing Protocol (AMQP):
Es un estándar abierto para enviar mensajes entre aplicaciones y/o organizaciones. Este
estándar nos permite eliminar el “vendor lock” en lo que respecta a la creación de
arquitecturas distribuidas ya que podemos utilizar cualquier intermediario y cambiarlo
cuando así lo queramos sin tener necesidad de cambiar el código que escribimos para
enviar o recibir los mensajes.

El protocolo AMQP resuelve varios problemas al mismo tiempo: por un lado, el protocolo
(en colaboración con un bróker de mensajería) se encarga de una transmisión sólida de
datos. Por otro lado, AMQP permite almacenar mensajes en una cola. Esto, a su vez,
permite una comunicación asíncrona: transmisor y receptor no deben actuar al mismo
ritmo. El receptor (consumidor) del mensaje no tiene por qué aceptar, procesar la
información directamente y confirmar la recepción al emisor (productor). En su lugar,
recuperará el mensaje de la cola cuando tenga capacidad disponible para ello. Esto
ofrece al productor, entre otras cosas, la posibilidad de seguir trabajando y se evitan los
tiempos de inactividad.


MQTT (Message Queue Telemetry Transport):
Fue desarrollado inicialmente por IBM, es un protocolo de tipo suscriptor-publicador
muy ligero. Generalmente, este protocolo se usa para intercambiar mensajes entre
dispositivos con unos recursos limitados como memoria o ancho de banda. Estos
dispositivos pueden ser sensores IoT o incluso una Raspberry Pi.

La implementación está realizada sobre el protocolo TCP/IP teniendo en cuenta estos
recursos limitados y posibles problemas en la conectividad y en la red. En la actualidad,
se ha convertido en la solución estándar de la industria para dispositivos IoT.


STOMP (Simple/Streaming Text Oriented Messaging Protocol):
Protocolo simple de mensajes orientado a texto (similar a HTTP) diseñado para ser
ligero. Es el único de estos protocolos que está basado en texto, con comunicaciones de
texto, como por ejemplo un JSON o un XML.

   ●​ Posee al igual que AMQP una cabecera del mensaje con propiedades y un cuerpo
      con el mensaje.
   ●​ No posee topics de subscripción, colas o intercambio de mensajes.
   ●​ Es también muy sencillo de implantar.
   ●​ Un consumidor se suscribe a los destinos que se indiquen.

STOMP puede ser utilizado por lo tanto para actualizar el estado e información de un
proceso en una página Web, una aplicación móvil, o en un proceso de tiempo real.


Una vez decidimos que queremos comunicarnos entre microservicios, inevitablemente lo
primero que hay que resolver es la definición de un protocolo de comunicaciones que
sea manejable tanto desde el punto de invocación como desde el punto de ejecución.

Actualmente, el stack más popular puede definirse a muy grandes rasgos como JSON
sobre REST sobre HTTPS. Básicamente es un formato de texto legible para humanos,
algo más entendible que XML.

La desventajas de este stack es que no está enfocado a requisitos de rendimiento
críticos. Si bien nos permite la ejecución paralela de múltiples peticiones, nos
encontramos con varios puntos desfavorables:
    ●​ El protocolo HTTP solo admite una petición por conexión. Esto implica que la
       negociación entre los microservicios se debe realizar una vez por invocación
       remota.

   ●​ El formato preferido, JSON, se codifica como texto, habitualmente como UTF-8. El
      tamaño del mensaje sería hasta diez veces menor en un formato binario, ya que
      como sabemos el texto plano es muy comprimible.
Estos inconvenientes no suponen un gran problema en aplicaciones monolíticas, ya que
generalmente el receptor del mensaje no necesita a su vez realizar peticiones a servicios
remotos, más allá de la habitual base de datos. Sin embargo, en los microservicios en
plataformas de virtualización, nos encontramos con que una sola petición a un servicio
puede ramificarse y extenderse a cierta cantidad de servicios auxiliares. De ahí que
empiece a notarse una acumulación de latencia que puede resultar dañina a la hora de
cumplir con un determinado indicador de rendimiento, especialmente si se trata de
componentes en los que la velocidad en la respuesta es crítica.

Por tanto, ya hace años que se han ido desarrollando metodologías, componentes y
protocolos que se orientan a minimizar la latencia inherente a un stack de microservicios
distribuidos.

Cuando buscamos opciones para optimizar la comunicación entre nuestros
microservicios, nos encontraremos con que existen por lo menos dos opciones que
comparten las deseables características de ser abiertas, tener una buena base de
usuarios e incluso en algún caso basarse en estándares, como las siguientes:
   ●​ gRPC.
   ●​ JSON sobre HTTP/2.


gRPC
Este RPC tiene su origen en Google, que lo desarrolló para consumo interno. Se ha ido
haciendo Open Source por fases: en 2004 se abrió al público el subcomponente de
Protocol Buffers, y más adelante se liberó el resto.

Se compone de un IDL (Interface Description Language) y un formato binario de
mensajes serializados. Los protocol buffers son los mensajes que el IDL gestionará para
realizar las invocaciones remotas. Además hace uso del protocolo HTTP/2 para el
transporte, con las ventajas que nos da el basarse en un estándar global que muchos
servidores de aplicaciones ya soportan nativamente.

Tiene una gran eficiencia debido a que los mensajes se transportan en binario y
comprimidos, de modo que el tamaño es muy pequeño.


REST sobre HTTP/2
gRPC es un frameworks RPC end to end, con su IDL y formato binario específico. Sin
embargo, la opción de usar JSON-REST sobre HTTP/2 es una opción muy atractiva que
merece la pena utilizar, ya que nos proporciona una optimización bastante buena sin
tener que tocar apenas el código que conocemos.

Por lo general se trata de desarrollar o actualizar nuestra aplicación usando las prácticas
ya conocidas para generar servicios REST (seguramente con JSON como formato). La
diferencia estará en el protocolo de transporte, que será HTTP/2, lo cual aportará
significativas ventajas en el rendimiento de modo casi del todo transparente.

HTTP/2 es un transporte que convierte los mensajes a binario comprimido, de modo que
el JSON que generamos como petición/respuesta reduce su tamaño en gran medida
antes de viajar por la red. La mejora es evidente, aunque ciertamente el formato de
mensajes de gRPC esté aún más optimizado.
El protocolo también soporta mantener un socket abierto con el servidor que enruta
todos los mensajes, minimizando el overhead de negociación HTTP. Esto es otra gran
ventaja a la hora de interconectar microservicios e incluso para gestionar la conexión
desde el cliente al servidor.

La monitorización, cacheo y balanceo de carga están ya resueltas desde hace años para
los servidores HTTP, así que no faltarán soluciones para estas necesidades.

Antes de optimizar los tiempos de respuesta de nuestros servicios, nos tendríamos que
preguntar:

   ●​ ¿Necesito optimizar hasta el último milisegundo?
   ●​ ¿Tengo la posibilidad de actualizar la infraestructura de servicio del cliente?
   ●​ ¿Me puedo permitir aprender una serie de temas como es un IDL y un lenguaje de
      dominio específico para gestionar las llamadas y respuestas en mis servicios?

En función de las respuestas, tendremos uno de dos escenarios: o bien usamos un
framework de RPC completo, como gRPC, o bien nos limitamos a usar REST sobre
HTTP/2. En el primer caso alcanzaremos la máxima optimización a un coste entre medio y
alto. En el segundo caso tendremos una optimización muy buena a un coste mínimo.

Por tanto, REST sobre HTTP/2 es la solución sencilla y barata para optimizar un stack de
microservicios. Y gRPC es la opción para una optimización máxima. No es difícil pensar,
incluso, en soluciones mixtas en las que los servicios menos críticos usen HTTP/2, y se
utilice gRPC para los puntos en los que sea necesario exprimir al máximo los tiempos de
respuesta.


5. Data Handling
Cada microservicio posee una base de datos privada para capturar sus datos e
implementar la respectiva funcionalidad de negocio. Además, las bases de datos de los
microservicios se actualizan únicamente a través de su servicio API.
Los servicios proporcionados por los microservicios se trasladan a cualquier servicio
remoto que soporte la comunicación entre procesos.



6. Contenido Estático
Después de que los microservicios se comunican entre sí, responden con el contenido
estático a un servicio de almacenamiento basado en la nube que puede entregarlo
directamente a los clientes a través de CDN (Redes de distribución de contenidos).

Aparte de los componentes anteriores, hay algunos otros componentes que aparecen en
una arquitectura de microservicios típica:



7. Management
Este componente se encarga de equilibrar los servicios en los nodos e identificar los
fallos.



8. Service Discovery
Actúa como una guía para que los microservicios encuentren la ruta de comunicación
entre ellos, ya que mantiene una lista de microservicios en los que se encuentran los
nodos.
Patrones de Diseño para Microservicios




Patrones de descomposición
Decompose by Business Capability (Descomposición por capacidad
empresarial):
Los microservicios tienen que ver con hacer que los servicios estén débilmente
acoplados, aplicando el principio de responsabilidad única. Un servicio debe ser lo
suficientemente pequeño como para que lo desarrolle un equipo pequeño y pueda
probarse fácilmente. Estos servicios se descomponen por capacidad empresarial. Una
capacidad empresarial es un concepto del modelado de arquitectura empresarial. Es algo
que hace una empresa para generar valor. Ejemplo:
   ●​ Administración de un catálogos de productos
   ●​ Administración de inventario
   ●​ Gestión de pedidos productos

Este patrón tiene los siguientes beneficios:
   ●​ Arquitectura estable ya que las capacidades comerciales son relativamente
      estables.
   ●​ Los equipos de desarrollo son multifuncionales, autónomos y organizados en
      torno a la entrega de valor comercial en lugar de características técnicas.
   ●​ Los servicios son cohesivos y están débilmente acoplados.


Decompose by subdomain (Descomposición por subdominio):
Descomponer una aplicación monolítica usando capacidades comerciales es un buen
comienzo, pero es posible encontrarse con clases que no son fáciles de descomponer. El
patrón Decompose by subdomain divide el modelo de dominio de la organización en
subdominios separados que están etiquetados como:
centrales (un diferenciador clave para el negocio), de apoyo (posiblemente relacionado
con el negocio pero no un diferenciador) o genéricos (no específico de la empresa).

Este patrón también es apropiado para sistemas monolíticos existentes que tienen
límites bien definidos entre módulos relacionados con subdominios. Esto significa que se
puede descomponer la aplicación monolítica convirtiendo los módulos existentes como
microservicios, pero sin reescribir significativamente el código existente.


¿Cómo identificar los subdominios?
La identificación de subdominios y, por lo tanto, de servicios requiere una comprensión
del negocio. Los subdominios se identifican analizando el negocio y su estructura
organizativa e identificando las diferentes áreas de especialización. Los subdominios se
identifican mejor mediante un proceso iterativo. Una manera para identificar
subdominios es ver la estructura de la organización, donde diferentes grupos pueden
corresponder a subdominios.
Decompose by Transaction (Descomposición por transacción)
En un sistema distribuido, una aplicación normalmente necesita llamar a varios
microservicios para completar una transacción comercial. Para evitar problemas de
latencia o problemas de confirmación en dos fases, puede agrupar sus microservicios en
función de las transacciones. Este patrón es apropiado si considera que los tiempos de
respuesta son importantes y sus diferentes módulos no crean un monolito después de
empaquetarlos.




Ventajas                                     Desventajas
  Tiempos de respuesta más rápidos.            Se pueden empaquetar varios módulos
                                               juntos, y esto puede crear un monolito.
  No necesita preocuparse         por   la
  coherencia de los datos.                     Mayor costo y complejidad debido a la
                                               implementación       de      múltiples
  Disponibilidad mejorada.                     funcionalidades en un microservicio, en
                                               lugar de como un microservicio
                                               separado.

                                               Los    microservicios   orientados a
                                               transacciones pueden crecer si la
                                               cantidad de dominios comerciales y
                                               dependencias entre ellos es alta.

                                               Es posible que se implementen
                                               versiones inconsistentes al mismo
                                               tiempo para el mismo dominio
                                               empresarial.
Strangler Pattern (Patrón Estrangulador)
¿Cómo se migra una aplicación monolítica a microservicios sin volver a desarrollar la
aplicación desde cero?

Reemplazar y reescribir una aplicación puede ser una inversión significativa. Reescribir
un subconjunto de funciones comerciales mientras ejecuta la aplicación actual en
paralelo puede reducir el riesgo y la velocidad de los cambios.

El patrón Strangler puede ser una solución. Esto crea dos aplicaciones separadas que
viven una al lado de la otra en el mismo espacio URI. Con el tiempo, la aplicación recién
refactorizada "estrangula" o reemplaza la aplicación original hasta que finalmente,
puede cerrar la aplicación monolítica.

Los pasos de la Aplicación del estrangulador son transformar, coexistir y eliminar:
   ●​ Transformar: crear un nuevo sitio paralelo con enfoques modernos.
   ●​ Coexistir: dejar el sitio existente donde está por un tiempo. Redirigir del sitio
      existente al nuevo para que la funcionalidad se implemente de forma incremental.
   ●​ Eliminar: eliminar la funcionalidad anterior del sitio existente.
          ○​ Aísle los elementos de una aplicación en grupos para que, si uno falla, los
             demás sigan funcionando.




¿Cómo seleccionar qué componentes estrangular/refactorizar primero?

Si es la primera vez que sigue el patrón de Stranger lo mejor es ir a lo seguro y
seleccionar un componente sencillo. Esto asegurará que se reúnan los conocimientos
prácticos y se aclimaten a los desafíos y las mejores prácticas antes de estrangular un
componente complejo.

Si hay un componente que tiene una buena cobertura de pruebas, empezar con este
componente puede dar a los equipos mucha confianza durante el proceso de migración.

Si hay componentes que se adaptan mejor a la nube y tienen requisitos de escalabilidad,
entonces empiece con uno de esos componentes.

El viaje de migración a la nube no es fácil y se encontrará con múltiples obstáculos. El
patrón de diseño Strangler le ayuda a hacer este viaje un poco indoloro y libre de riesgos,
ya que está tratando con pequeños componentes a la vez.

La reducción de la complejidad de una aplicación permite ofrecer funciones
empresariales con mayor rapidez. También permite escalar su aplicación en función del
aumento de la carga. Tener una canalización automatizada de CI/CD facilita mucho el
despliegue de los microservicios y puede hacer que la transición del monolítico a los
microservicios sea mucho más fácil.




Patrón Bulkhead
El patrón Bulkhead es un tipo de diseño de aplicaciones que es tolerante a errores. En
una arquitectura Bulkhead, los elementos de una aplicación se aíslan en grupos para que,
si se produce un error en uno de ellos, los demás sigan funcionando. Su nombre proviene
de las particiones en secciones (tabiques herméticos) del casco de un barco. Si el casco
de un barco corre peligro, solo se llenará de agua la sección dañada, lo que evita que el
barco se hunda.
Contexto y problema
Una aplicación basada en la nube puede incluir varios servicios, y cada servicio tiene uno
o varios consumidores. Una carga excesiva o un error en un servicio afectarán a todos los
consumidores del servicio.

Además, un consumidor puede enviar solicitudes a varios servicios al mismo tiempo y
usar recursos para cada solicitud. Cuando el consumidor envía una solicitud a un servicio
que no está configurada correctamente o que no responde, es posible que los recursos
utilizados por la solicitud del cliente no se liberen en el momento oportuno. Como las
solicitudes al servicio no se detienen, pueden agotarse. Por ejemplo, se puede agotar el
grupo de conexiones del cliente. En ese momento, las solicitudes que el consumidor
realiza a otros servicios resultan afectadas. En último término, el consumidor no puede
volver a enviar solicitudes a otros servicios, no solo al servicio original que no responde.

El mismo problema de agotamiento de recursos afecta a los servicios con varios
consumidores. Un gran número de solicitudes cuyo origen es un cliente puede agotar los
recursos disponibles en el servicio. Otros consumidores no pueden consumir el servicio,
lo que provoca un efecto de error en cascada.


Soluciones
Dividir las instancias del servicio en distintos grupos, en función de disponibilidad y carga
de los consumidores. Este diseño ayuda a aislar los errores y le permite mantener la
funcionalidad del servicio para algunos consumidores, incluso durante un error.

Los consumidores también pueden dividir los recursos, con el fin de asegurarse de que
los recursos usados para llamar a un servicio no afectan a los usados para llamar a otro
servicio. Por ejemplo, a un consumidor que llama a varios servicios se le puede asignar un
grupo de conexiones por cada servicio. Si un servicio empieza a fallar, solo afecta al
grupo de conexiones a dicho servicio, lo que permite al consumidor seguir usando los
restantes.


Las ventajas de este patrón son:
   ●​ Aislar los consumidores y servicios de errores en cascada. Un problema que afecta
      a un servicio o a un consumidor se puede aislar en su propio compartimento, lo
      que evita que el error afecte a toda la solución.
   ●​ Le permite conservar cierta funcionalidad si se produce un error del servicio.
      Otros servicios y características de la aplicación continuarán funcionando.
   ●​ Permite implementar servicios que ofrecen una calidad de servicio diferente a las
      aplicaciones consumidoras. Se puede configurar que un grupo de consumidores
      de alta prioridad use los servicios de alta prioridad.

El siguiente diagrama muestra compartimentos estructurados en torno a grupos de
conexiones que llaman a los servicios individuales. Si en Service A se produce algún
error o provoca algún otro problema, se aísla el grupo de conexiones, con lo que solo
resultan afectadas las cargas de trabajo que usan el grupo de subprocesos asignado a
Service A. Las cargas de trabajo que usan Service B y C no resultan afectadas y pueden
seguir funcionando sin interrupción.
Problemas y consideraciones
   ●​ Definir particiones en torno a los requisitos técnicos y empresariales de la
      aplicación. Al dividir los servicios en compartimentos, tenga en cuenta el nivel de
      aislamiento que ofrece la tecnología, así como la sobrecarga en términos de costo,
      rendimiento y capacidad de administración.

   ●​ Considere la posibilidad de combinar estos compartimentos con los patrones
      Retry, Circuit Breaker para proporcionar un control de errores más sofisticado.

   ●​ Al dividir los consumidores en compartimentos, considere la posibilidad de usar
      procesos, grupos de subprocesos y semáforos. Algunos proyectos como
      resilience4j ofrecen un marco para crear compartimentos de consumidor.

   ●​ Al dividir los servicios en compartimentos, considere la posibilidad de
      implementarlos en máquinas virtuales, contenedores o procesos independientes.
      Los contenedores ofrecen un buen equilibrio de aislamiento de recursos con poca
      sobrecarga.

   ●​ Los servicios que se comunican mediante mensajes asincrónicos se pueden aislar a
      través de distintos conjuntos de colas. Cada cola puede tener un conjunto
      dedicado de mensajes de procesamiento de instancias en la cola o un único grupo
      de instancias que usa un algoritmo para quitar de la cola y enviar el
      procesamiento.


Cuándo usar este patrón
Este patrón se usa para:
   ●​ Aislar los recursos que se usan para consumir un conjunto de servicios backend,
      sobre todo si la aplicación puede proporcionar cierto nivel de funcionalidad,
      aunque no responda uno de los servicios.
   ●​ Aislar los consumidores críticos de los consumidores estándares.
   ●​ Proteger la aplicación de errores en cascada.

Este patrón puede no ser adecuado cuando:
   ●​ Puede que no se acepte un uso menos eficaz de los recursos en el proyecto.
   ●​ La complejidad agregada no es necesaria.



Patrón Sidecar
El patrón Sidecar está ganando popularidad y una mayor adopción dentro de la
comunidad. La evolución de la arquitectura de servicios mesh ha cambiado las reglas del
juego. Este patrón desplaza la complejidad asociada a la arquitectura de microservicios a
una capa de infraestructura separada y proporciona muchas funcionalidades como el
equilibrio de carga (Load Balance), Service Discovery, gestión del tráfico, Circuit Breaker,
telemetría, Retry, etc.

Separar las funcionalidades de una aplicación en un proceso aislado puede ser visto
como un patrón Sidecar. El patrón sidecar le permite añadir una serie de capacidades a su
aplicación sin necesidad de código de configuración adicional para componentes de
terceros.




Al igual que un sidecar se acopla a una moto, en la arquitectura de software un sidecar se
acopla a una aplicación principal y amplía/mejora sus funcionalidades. Un sidecar está
débilmente acoplado a la aplicación principal.

Por ejemplo si tenemos varios microservicios que se comunican entre sí para determinar
el costo de un producto; cada microservicio necesita tener funcionalidades como la
monitoreo, logs, configuración, etc. Todas estas funcionalidades se implementan dentro
de cada uno de estos microservicios utilizando algunas bibliotecas de terceros. Pero
esto es redundante y de alguna manera aumenta la complejidad de los microservicios y
más si están escritos en frameworks y lenguajes heterogéneos.
El Patrón Sidecar va a permitir el diseño de contenedores modulares. Los cuales con
funcionalidades diversas van a poder ser reutilizados en diferentes partes con mínimos
cambios.

Un sidecar, se ejecuta en un grupo de contenedores, como un contenedor aparte,
compartiendo mismo volumen y red.

Los usos más comunes en donde se suele emplear el sidecar es en el envío de logs,
monitorización de logs y agentes de monitorización.


Ventajas de utilizar un patrón Sidecar:
   ●​ Reduce la complejidad en el código del microservicio al abstraer las
      funcionalidades comunes relacionadas con la infraestructura a una capa diferente.
   ●​ Reduce la duplicación de código en una arquitectura de microservicios ya que no
      es necesario escribir código de configuración dentro de cada microservicio.
   ●​ Proporciona un acoplamiento débil entre el código de la aplicación y la plataforma
      subyacente.



Patrones de Integración
Cuando una aplicación se divide en microservicios más pequeños, hay algunos puntos
que deben abordarse:
   ●​ Hay múltiples llamadas para múltiples microservicios por diferentes canales.
   ●​ Existe la necesidad de manejar diferentes tipos de protocolos.
   ●​ Diferentes clientes pueden necesitar un formato diferente de respuestas.


Patrón Aggregator
Agregador en el mundo de la informática se refiere a un sitio web o programa que
recoge elementos de datos relacionados y los muestra como un todo. En los
microservicios, el agregador es una página web básica que invoca varios servicios para
obtener la información requerida o lograr la funcionalidad requerida.




Además, dado que la fuente de salida se divide al romper la arquitectura monolítica en
microservicios, este patrón resulta beneficioso cuando se necesita una salida
combinando datos de múltiples servicios. Así, si tenemos dos servicios que tienen cada
uno su propia base de datos, entonces un agregador que tenga un único ID de
transacción, recogería los datos de cada microservicio individual, aplicaría la lógica de
negocio y finalmente lo publicaría como un endpoint REST. Posteriormente, los datos
recogidos pueden ser consumidos por los respectivos servicios que requieren esos datos
recogidos.

El patrón de diseño aggregator se basa en el principio DRY. Basado en este principio,
puedes abstraer la lógica en un microservicio compuesto y agregar esa lógica de negocio
particular en un servicio.

Hay tres formas diferentes de utilizar el patrón de Aggregator:
   ●​ Chain Pattern (Chain of Responsibility Pattern)
   ●​ Parallel Pattern (Scatter gather pattern)
   ●​ Branch Pattern


Patrón Chain
Supongamos que tenemos tres servicios llamados A, B y C. La solicitud del cliente es
recibida primero por el servicio A, Necesitamos cierta información de la respuesta de A
antes de proceder con la solicitud del servicio B. En otras palabras, el servicio A necesita
ser completado antes de iniciar B y C. El segundo servicio B se comunica con el tercero
para generar la salida consolidada. Todos estos servicios utilizan peticiones o respuestas
HTTP síncronas para la mensajería. Además, hasta que la petición pasa por todos los
servicios y se generan las respectivas respuestas, el cliente no obtiene ninguna salida.
Por lo tanto, siempre se recomienda no hacer un encadenamiento largo, ya que el cliente
esperará hasta que la cadena se complete.




Esto suele ocurrir en la conversión de aplicaciones monolíticas a microservicios. Y
también en procesos que deben ocurrir uno tras otro.


Patrón Parallel
En una aplicación, algunos servicios pueden proceder simultáneamente para obtener
una única funcionalidad. Supongamos que los servicios A y B pueden ejecutarse
independientemente. Cada servicio tarda 10ms en completarse. La agregación ocurre
después de recibir cada respuesta de ambos servicios. Teóricamente, si utilizamos la
agregación paralela, esta funcionalidad puede completarse en 10-15ms. Pero el patrón
de cadena procede a estos servicios uno tras otro. Esto significa que toda la
funcionalidad toma más de 20ms. Por lo tanto, y mientras sea posible, hay que fomentar
la agregación paralela en los microservicios.


Patrón Branch

Es posible que un microservicio necesite obtener los datos de varias fuentes, incluidos
otros microservicios. El patrón branch es una combinación del patrón aggregator y chain
permitiendo el procesamiento simultáneo de solicitudes / respuestas de dos o más
microservicios. El microservicio invocado puede invocar a otros microservicios utilizando
el patrón chain. Ejemplo: algunas aplicaciones tienen situaciones de decisión antes de
ejecutar el siguiente servicio. Supongamos que A, B y C son tres servicios diferentes.
Primero, A se ejecuta, y luego B o C se ejecuta dependiendo de la respuesta de A. Por lo
tanto, hay una situación de toma de decisiones después de que A se ejecute.



Patrón de proxy
Es posible que en una aplicación, los requisitos del cliente pueden cambiar con
frecuencia. Por ello, los servicios deben cambiar con las nuevas características. Además,
la aplicación puede tener algunas actualizaciones de parches. Este es el lugar donde el
patrón proxy encaja en el sistema. El patrón proxy puede utilizarse para gestionar
algunas versiones diferentes de un servicio concreto hasta que los clientes se actualicen
a la nueva versión.




Patrón Client-side UI composition
Cuando los servicios se desarrollan mediante Decompose by Business Capability
(Descomposición por capacidad empresarial), los servicios responsables de la
experiencia del usuario deben extraer datos de varios microservicios. En una aplicación
monolítica, por lo general hay solo una llamada desde la interfaz de usuario a un servicio
de backend para recuperar todos los datos y actualizar / enviar la página de la interfaz de
usuario. Sin embargo, con los microservicios no es lo mismo, la UI debe diseñarse como
un esqueleto con múltiples secciones / regiones de la pantalla / página. Cada sección
realizará una llamada a un microservicio de backend individual para extraer los datos.



Patrones de base de datos
Al definir la arquitectura de la base de datos para microservicios, debemos considerar los
puntos siguientes:
   ●​ Los servicios deben estar débilmente acoplados. Se pueden desarrollar,
       implementar y escalar de forma independiente.
   ●​ Las transacciones pueden imponer invariantes que abarcan múltiples servicios.
   ●​ Algunas transacciones necesitan consultar datos que son propiedad de varios
       servicios.
   ●​ A veces, las bases de datos deben replicarse y compartirse para poder escalar.
   ●​ Los diferentes servicios tienen diferentes requisitos de almacenamiento de datos.

Pero, cuando se desea empezar a aplicar microservicios dentro del desarrollo de
software: desarrollos monolíticos implica, con alta probabilidad, bases de datos
monolíticas. Así como las aplicaciones monolíticas concentran el dominio de negocio de
una empresa, las bases de datos monolíticas también lo hacen. Bases de datos de
tamaño considerable y relacionales dónde podemos encontrar toda la información de
negocio y transacciones de una empresa.
En general este modelo se arrastra hace varios años y es complejo de cambiar debido a
diferentes factores y realidades de cada empresa: costos de desarrollo, reportes
existentes, gestión de los DBA’s y la propia cultura de la organización.


Database per Service (Base de datos por Servicio)
La primera recomendación es que si, de forma seria y progresiva, la decisión es aplicar
microservicios, todo nuevo desarrollo sea realizado con una base independiente y
pensada para ese subdominio de negocio. Debe ser privado para ese servicio
únicamente. Solo debe acceder a ella la API de microservicio. Otros servicios no pueden
acceder a él directamente.


Shared Database per Service (Base de datos compartida por servicio)
Hemos hablado de que una base de datos por servicio es ideal para microservicios. Pero
si la aplicación es monolítica, la desnormalización no es tan fácil. Una forma de resolver
esto, es usar tablas privadas por servicio.

La base de datos compartida está aislada en un contenedor dedicado y, además, puede
encapsularse mediante un microservicio dedicado con una API de acceso a datos
genéricos. La base de datos en contenedores se administra de forma independiente y
cuenta con el respaldo de la infraestructura necesaria para escalar con su uso requerido
y para la conmutación por error durante condiciones de falla. Además es posible poner
privadas las tablas dentro de la base de datos para aislar conjuntos de datos para los
microservicios específicos.
Command Query Responsibility Segregator (CQRS)
En forma resumida, el patrón CQRS se enfoca en el concepto de tener modelos
diferentes: uno para manipular datos, otro para la lectura de la información y un
componente de sincronización entre modelos.

Todo diseño de microservicios tiene el modelo de base de datos por servicio o la base de
datos compartida por servicio. Pero, en el modelo de base de datos por servicio, no
podemos implementar una consulta ya que el acceso a los datos está limitado a una sola
base de datos. Por lo tanto, en este escenario se puede utilizar el patrón CQRS. Según
este patrón, la aplicación se dividirá en dos partes:

   ●​ Comando: La parte de comandos manejará todas las peticiones relacionadas con
      CREATE, UPDATE, DELETE
   ●​ Consultas: se encargará de las vistas materializadas. Las vistas materializadas se
      actualizan a través de una secuencia de eventos que se crean utilizando el patrón
      Event Sourcing.




Patrón Event Sourcing
Event sourcing es un patrón que se combina con CQRS. Básicamente, la idea es que cada
cambio que ocurre sobre un modelo sea transformado en un evento y propagado a
través de un message bus. Luego, diferentes clientes pueden consumir estos eventos y
generar su propio modelo de persistencia de información.
Desventajas:
   ●​ Suele ser costoso de implementar.
   ●​ Requiere cierto nivel técnico de los desarrolladores para evitar errores de
       implementación.

Ventajas:
   ●​ Event sourcing presenta varias ventajas de implementación siendo el más
      significativo que es un modelo altamente escalable. Hoy contamos con message
      brokers que resuelven su implementación (por ejemplo, RabbitMQ o Kafka).
   ●​ Si la aplicación está pensada para que trabaje con flujos de eventos, su
      implementación es simple y, al ser un modelo asincrónico, la consistencia de
      información se mantiene.



Patrón de saga
Cuando cada servicio tiene su propia base de datos y una transacción comercial abarca
varios servicios, ¿cómo garantizamos la coherencia de los datos entre los servicios? Para
garantizar la corrección de una transacción, debe ser atómica, coherente, aislada y
duradera (ACID).

Por lo que en nuestra arquitectura nos vamos a encontrar con el problema de cómo
tratar con transacciones que dependen de otros servicios. Podríamos definir Saga como
una secuencia de transacciones locales, en la que cada transacción local actualiza
mediante algún tipo de evento la siguiente transacción que se debe realizar. Si se da el
caso en el que una transacción falla, entonces la saga tiene que ejecutar una serie de
transacciones para poder deshacer los cambios que fueron realizados y dejar toda la
información de forma consistente, es decir, debe realizar una compensación.

Podríamos encontrar Sagas en dos diseños de microservicios, Coreografía y
Orquestación.


Patrón Saga con Orquestación
Podríamos definir una orquestación en microservicios, como aquella arquitectura en la
que un coordinador gestiona las transacciones a realizar. Haciendo una similitud con una
orquesta de música, tendrías los músicos que son coordinados por el director.

Ejemplo: En nuestra tienda online tenemos dos microservicios, Order Service y Client
Service. Cada uno tiene su propia base de datos. El funcionamiento sería cuando un
cliente realiza un pedido (Order Service) y se envía un evento a Client Service para
analizar si tiene saldo.

El diagrama anterior muestra el flujo de un pedido por parte de un cliente teniendo un
orquestador entre los microservicios. Como se puede ver la pieza que se encarga de
dirigir todas las llamadas entre los microservicios es el orquestador.

Flujo:
   1.​ El cliente ordena un pedido.
   2.​ El servicio guarda en base de datos estado «pendiente de confirmación».
   3.​ El servicio pedido realiza una petición al orquestador para comenzar la
       transacción.
   4.​ El orquestador envía una petición para actualizar el saldo del cliente.
   5.​ El servicio actualiza el saldo del cliente en base de datos.
   6.​ Se envía una información con el saldo disponible del cliente al orquestador.
   7.​ El orquestador envía la respuesta al servicio pedido.
   8.​ El servicio order actualiza el estado a «pedido envíado»

Este sería el “camino exitoso” de un pedido, pero ¿qué pasaría si el cliente no tiene
saldo? habría que hacer un rollback. Básicamente el servicio de cliente devolvería «Saldo
insuficiente» y habría que cambiar el estado del registro a «fail».


Rollback en una Orquestación con Saga
En el ejemplo de tienda online se da el caso que el cliente no tiene suficiente saldo para
pagar el artículo por lo que vamos a implementar un rollback o un sistema de
compensación en nuestra arquitectura de orquestación, y en nuestro caso en el flujo
cambiarían los puntos 6, 7 y 8.
  6. Se envía un mensaje con que el saldo del usuario es insuficiente.
  7. El orquestador envía la respuesta al servicio pedido con el saldo insuficiente
  8. El servicio order actualiza el estado a «saldo insuficiente.»

Ventajas:
Al implementar una orquestación vamos a conocer de una manera fácil el flujo que va a
llevar cada transacción, al estar comunicado cada servicio con una pieza central que es el
«orquestador». Además la complejidad de las transacciones se va a mantener linear y se
evitan las dependencias cíclicas.

Desventajas:
Todo esto se consigue gracias a una pieza central que se encarga de orquestar toda la
arquitectura (podría ser conductor), pero si esta pieza contiene mucha lógica, su
mantenimiento se hará más complejo.



Patrón Saga con Coreografía
Como una similitud en coreografía, en Arquitectura de Software, cada servicio o
microservicio funciona de manera independiente y se comunicará con otros a través de
eventos para decidir la siguiente acción a realizar.

A diferencia de una orquestación, aquí no tendremos una pieza central en la que se
«orquestará» la siguiente acción o paso a realizar, sino que se enviarán eventos, que en
este caso serán procesados por ejemplo por kafka.

Con este patrón Saga es muy importante un ID para cada transacción de modo que
cuando se envíen eventos, todos los servicios que escuchan sepan en todo momento a
qué transacción corresponde.
El proceso o flujo que se seguirá será la siguiente:




   1.​ El cliente ordena un pedido.
   2.​ El servicio guarda en base de datos estado «pendiente de confirmación».
   3.​ El servicio pedido realiza una petición mediante un mensaje.
   4.​ El servicio cliente escucha la petición y guarda en base de datos la actualización
       del saldo del cliente
   5.​ El servicio envía un mensaje con el saldo disponible.
   6.​ El servicio pedido (Order Service), analiza el mensaje recibido, el cual lleva
       informado que el cliente tiene saldo suficiente.
   7.​ Se actualiza la base de datos y se envía el pedido.

Este sería el proceso normal de la realización de un pedido de un cliente.


Rollback en una Coreografía con Saga
El anterior proceso, sería el típico proceso en el que todo ha ido bien, pero ¿cómo sería
una compensación si nuestro cliente no tiene saldo suficiente?.

Una compensación en una coreografía es algo más complejo que con una orquestación, a
no ser que el flujo sea parecido al de nuestro ejemplo con 7 pasos. Cuanto más pasos
tenga nuestro flujo más complejo es realizar un sistema de compensación.

A continuación se muestran los pasos que se llevarían para hacer un rollback de nuestro
ejemplo de coreografía, en el caso en el que el cliente no tenga saldo suficiente:
  6. Se envía un mensaje con que el saldo del usuario es insuficiente a un broker de
  kafka.
  7. El Servicio Order Service recibe ese mensaje y actualiza el estado a «saldo
  insuficiente.»

Ventajas:
Implementar un patrón Saga en una coreografía es bastante sencillo, cada servicio
dependerá de otro del que se habrá comunicado mediante algún tipo de evento para
llevar a cabo alguna transacción. Hasta este punto es bastante fácil, este sistema
funcionará muy bien con arquitecturas en las que se lleven pocas transacciones, como ha
sido nuestro ejemplo.

Desventajas:
¿Qué sucederá con sistemas en los que se tengan muchas transacciones? En ese caso
sería muy complejo saber qué servicios van a escuchar o recibir qué eventos, y además
implementar un sistema de compensación sería todavía más complejo.
