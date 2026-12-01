Microservicios

Introducción
El concepto de arquitectura de microservicios ha surgido recientemente impulsado por la
industria (Netflix, Amazon, Google, Microsoft ) ganando popularidad. El enfoque se refiere a
una forma de diseñar software como un conjunto de pequeños servicios independientes que
cooperan entre sí mediante protocolos livianos de comunicación. Estos servicios se
construyen y despliegan de forma individual.

El término microservicios, a pesar de la atención recibida, carece aún de una definición
estandarizada, pero diferentes autores definen de manera similar.



Definición
Chris Richardson define como "un repositorio de código pequeño, autónomo y desplegado
independientemente de los demás". Se desarrollan y diseñan en base a una capacidad de
negocio concreta y pueden ser vistos como una aplicación independiente del resto de
microservicios, aún cuando coexistan para la implementación del sistema completo.

Martin Fowler y James Lewis la describen como: “una manera de diseñar aplicaciones de
software en servicios independientes”. Los autores agregan que cada servicio da soporte a
una funcionalidad de negocio puntual y se despliega de forma independiente y
automatizada. Mencionan también que para la implementación de cada servicio, pueden
usarse diferentes tecnologías y persistencia de datos, lo cual permite utilizar la tecnología
apropiada para cada funcionalidad.

Fowler y Lewis afirman que la arquitectura de microservicios plantea simplificar el protocolo
de comunicación, y mover la complejidad y el ruteo a los propios microservicios, refieren al
enfoque como "componentes inteligentes, comunicaciones tontas" ("Smart endpoints, dumb
pipes"). En dicho enfoque, se propone utilizar protocolos livianos como HTTP y REST, o
mensajería con intermediarios simples.

Newman en destaca por otro lado que cada microservicio además de ser autónomo, se en-
carga de una única tarea, de la cual es responsable. Esto se alinea al enfoque de Robert
Martin para un buen diseño, denominado principio de responsabilidad única (Single
Responsability Principle). Para determinar cuáles microservicios son construidos y su
responsabilidad, se descompone el dominio del problema en funcionalidades de negocio, en
base a las cuales se construyen los microservicios.


Características
Como características principales de los microservicios se destacan:
  ● Se desarrollan en base a una capacidad de negocio concreta.
  ●   Deben ser tratados como una “caja negra”, ya que conocer su implementación no
      es requerido por ningún servicio externo.
  ●   Encargados de una única funcionalidad concreta.
  ●   Exponen dicha funcionalidad mediante uno o más endpoints pero abstrayendo
      totalmente a agentes externos de la implementación concreta.
  ●   Límites claros entre los distintos servicios, que permite lograr independencia con
      respecto a la implementación concreta de cada servicio, lo que deriva en menor
      acoplamiento y mayor cohesión.
  ●   Independientes, al ocultar su implementación y solo comunicarse a través de una
      interfaz son capaces de ser mantenidos, desplegados, desarrollados y probados de
      manera independiente.
  ●   Un único equipo reducido de programadores puede escribir y mantener un servicio.
  ●   No es necesario que los servicios compartan el mismo stack tecnológico, las
      librerías o los frameworks.



Ventajas
  ●   Independencia: Cada microservicio se implementa de manera independiente del
      resto. Este hecho provoca que se puedan implementar en paralelo, se puedan
      desplegar según sea necesario y el mantenimiento sea más simple. Esto se
      materializa en mejoras rápidas y continuas de cada funcionalidad.

  ●   Equipos autónomos y ágiles: Esta arquitectura permite que los equipos de
      desarrollo sean autónomos, desacoplados y pequeños. Como consecuencia, cada
      microservicio es desarrollado por un único equipo, implicando que la velocidad de
      desarrollo sea considerablemente mayor.

  ●   Versatilidad de tecnologías: Los equipos son libres en lo que respecta a la
      selección de lenguaje, tecnologías, y frameworks, incluida la base de datos que
      mejor se adapte al servicio y funcionalidad. Cada servicio se puede implementar en
      el hardware que mejor se adapte a sus requisitos referentes a recursos. Se elimina
      cualquier compromiso a largo plazo con un stack tecnológico puntual y se logra
      adoptar nuevas tecnologías con mayor agilidad, provocando que se pueda
      experimentar con nuevas tecnologías, con un riesgo significativamente menor.

  ●   Aislamiento y resiliencia: Cuantos más microservicios integren el sistema, más
      complejo será y mayor probabilidad de fallas experimentará, es por este motivo, que
      se debe asegurar que cada uno de los servicios sea tolerante a fallas y pueda
      recuperarse luego de la ocurrencia de una.
      El aislamiento de las posibles fallas de un sistema debe ser considerado desde su
      diseño, la arquitectura de microservicios ayuda a lograr esto ya que el alcance de
      cada servicio está bien delimitado.

  ●   Escalabilidad: Debido a la independencia de los servicios, es que cada uno puede
      escalar de manera individual, sea horizontal o verticalmente.
Desventajas
No existe tecnología que no traiga aparejada desventajas o complicaciones, y la
arquitectura de microservicios no es la excepción.

   ●   Descomponer en servicios: No existe un algoritmo concreto y bien definido para
       descomponer un sistema en servicios. El trabajo de diseño que requiere la etapa de
       descomposición es extremadamente desafiante ya que un mal diseño podría
       provocar desaprovechamiento de los beneficios de esta arquitectura.

   ●   Los sistemas distribuidos son complejos: Los desarrolladores deben ser capaces
       de lidiar con la complejidad que requiere un sistema distribuido, se deben
       implementar mecanismos de comunicación entre los distintos servicios, además de
       diseñar los servicios de forma tal que sean capaces de manejar fallas parciales y
       tratar con un servicio remoto ya sea que no esté disponible o que exhiba alta
       latencia.

   ●   Decidir cuándo adoptar este enfoque: Otro problema con el uso de la arquitectura
       de microservicios es decidir en qué punto durante el ciclo de vida de la aplicación se
       debe utilizar. Al desarrollar la primera versión de una aplicación, a menudo no se
       presentan los problemas que ésta resuelve, por lo cual el uso de una arquitectura
       elaborada y distribuida ralentizará el desarrollo. Sin embargo, en etapas más
       avanzadas, cuando las aplicaciones comienzan a crecer rápidamente y se vuelven
       más complejas, comienza a tener sentido descomponer funcionalmente la aplicación
       en un conjunto de microservicios.

   ●   Consistencia: Al involucrar una gran cantidad de servicios independientes
       interactuando entre sí para satisfacer un objetivo en común, hacen de la
       consistencia de los datos una de los grandes desafíos a superar.

   ●   Observación: El hecho de tener múltiples sistemas desplegados al mismo tiempo
       complejizan considerablemente la tarea de observación de fallas y seguimiento de la
       evolución del sistema como un todo.

   ●   Seguridad: Cuantos más servicios independientes coexisten mayor es el desafío de
       la gestión de la seguridad contemplando que se deben aplicar políticas de seguridad
       que protejan a todos estos servicios.



Comparación con Arquitectura Monolítica
Es útil para entender en más detalle la arquitectura de microservicios, compararla con la
arquitectura monolítica. Se denomina a un sistema monolítico cuando consiste en una
unidad de código singular, que ejecuta en un único proceso y espacio de memoria. En estos
casos, la implantación del sistema se realiza en forma íntegra como unidad, y este ejecuta
en el mismo ambiente y proceso. Además, las llamadas entre componentes (como ser
clases, funciones o demás) son hechas con invocaciones de funciones en memoria.
Si bien la arquitectura monolítica en determinados casos es la opción más adecuada, la
arquitectura de microservicios resuelve ciertas limitantes que presentan los tradicionales
sistemas monolíticos. Algunas de estas limitantes son:
    ● Cambios en el sistema: Sin importar su tamaño, requieren del despliegue del
       sistema entero.

   ●   En general se utiliza la misma plataforma tecnológica para el sistema entero, en
       vez de tecnología especializada para cada servicio o tarea particular del sistema.

   ●   Para realizar escalamiento, se debe escalar el sistema entero, incluso si la
       limitante son componentes puntuales.

   ●   Al aumentar el tamaño del sistema, la curva de aprendizaje para nuevos
       desarrolladores también aumenta, así como la complejidad de la gestión de
       configuración, pruebas y las tareas de mantenimiento, elevando los costos del
       sistema.

   ●   Actualizar la tecnología en la cual se basa el sistema o sus dependencias, es a
       menudo problemático, lo cual evita que el sistema reciba beneficios de
       actualizaciones o tecnologías nuevas.

   ●   Al aumentar el tamaño del sistema, también aumenta la complejidad del mismo, lo
       cual puede hacer del mantenimiento una tarea compleja.

   ●   Al aumentar el tamaño del sistema, la coordinación entre los distintos equipos
       necesita ser alta.

   ●   Al ser el sistema una unidad, se convierte en un único punto de falla.



Granularidad de los microservicios
Para diferenciar los microservicios de servicios web tradicionales, es importante definir el
tamaño que debe tener un microservicio para que se identifique como tal. Esta es una
decisión de diseño relevante: si la separación es demasiado granular, entonces es posible
que encontremos problemas de latencias o fallos que pueden pueden agravar y degradar la
calidad del sistema. Por otro lado, si los microservicios son demasiado grandes, el sistema
se comporta de forma similar a un monolítico.

Sam Newman afirma que debe ser posible reescribir un microservicio en dos semanas o de
lo contrario su tamaño es demasiado grande.

IBM afirma que la forma de definir el tamaño de un microservicio es mediante las
necesidades de negocio, asignando a cada microservicio una y solo una responsabilidad de
negocio bien definida y limitada.
Martin Fowler comenta que empresas poseen equipos de hasta seis personas
manteniendo seis microservicios. Lo cual implica la medida de una persona manteniendo un
microservicio.



Comunicación entre microservicios
Existen dos estrategias para implementar la comunicación entre servicios:
   ● Coreografía: Se delega la responsabilidad de la toma de decisiones y la
       secuenciación. Se comunican principalmente mediante el intercambio de eventos.
   ● Orquestación: Se centraliza la lógica de coordinación en un orquestador (una
       especie de maestro de ceremonia). El orquestador envía mensajes a los
       participantes indicando cuál es la operación que tienen que invocar.

No existe estandarización en cuanto al uso de estos dos enfoques. Por un lado, Sam
Newman destaca que si se utiliza orquestación, el sistema tiene un nivel de acoplamiento
más bajo y mayor flexibilidad ante cambios. Sin embargo, se requiere trabajo extra para
monitorear y controlar todos los procesos. Al mismo tiempo, se destaca que los sistemas se
vuelven más frágiles debido a que se introduce un único punto de falla. Es por estos
motivos, que dicho autor recomienda el uso de coreografía.
Mientras que parte, Chris Richardson recomienda la utilización de coreografía para
interacciones sencillas y orquestación para las comunicaciones que requieren mayor
complejidad.



Problemas de la Arquitectura de Microservicios

Varios autores han afirmado que la arquitectura de microservicios no es una solución única
aplicable a todos los requerimientos. Esta presenta desafíos y problemas a considerar, que
hacen que su elección para un sistema deba ser evaluada cuidadosamente.

Uno de los desafíos de la arquitectura es la complejidad operacional. Esta se debe a la
necesidad de gestionar y mantener una cantidad considerable de microservicios, lo cual
motiva a las empresas a la aplicación de DevOps. También, impulsa al uso de estrategias
relacionadas como despliegue continuo y entrega continua.

Por otro lado, se heredan problemas relacionados a los sistemas distribuidos:
   ● Cada nuevo microservicio adiciona a:
            ○ Latencia en la comunicación por red.
            ○ Latencia en el empaquetado y procesamiento de mensajes para el uso de
                JSON.
            ○ Latencia de aplicar seguridad a la información (encriptación al usar
                SSL/TLS).
            ○ Posibles demoras por fallas temporales o intermitencias a nivel del protocolo
                TCP/IP.
   ● Problemas de fallas en cascada.
   ● Complejidad de supervisión del sistema.
   ●   Complejidad en la identificación de las fallas y problemas.



Patrones y buenas prácticas de microservicios
Al igual que los patrones de diseño de software describen problemas que se presentan
repetidamente en la fase de diseño del software, en lo que refiere a la arquitectura de
microservicios el concepto es el mismo. Esto se debe a que como todo enfoque
arquitectónico, posee ciertas desventajas que se presentan comúnmente. Por este motivo,
es de sumo interés contar con soluciones del estilo que los patrones aportan.

Richardson presentó un conjunto de patrones para microservicios que abarca varios
aspectos de diseño como: descomposición en microservicios, variantes de despliegue,
persistencia, control de fallas y seguridad, entre otros.
Circuit breaker




Este patrón, plantea llevar un registro de las llamadas exitosas y fallidas entre dos servicios.
Si el ratio de invocaciones fallidas de un servicio a otro supera un umbral, el circuito “se
abre”. Esto significa que todas las invocaciones futuras fallarán ante la vista del cliente, pero
en realidad, la invocación no se hará, evitando sobrecargar el servicio.

Después de un período de tiempo previamente definido, el circuito pasa a un estado
intermedio, donde ante las primeras nuevas invocaciones si el circuito sigue fallando vuelve
al estado abierto y en caso de éxito se cierra y pasa a realizar todas las invocaciones con
normalidad.

Las propiedades que usualmente se configuran en este patrón son:
   ● Tiempo de expiración: Tiempo que espera el componente Circuit Breaker antes de
       dar una invocación por fallida si no hay respuesta.
   ● Reintentos: Cantidad de reintentos que puede hacer el componente Circuit Breaker
       antes de transmitir la falla al cliente.
   ● Umbral: Cantidad de fallas que provocarían que el componente Circuit Breaker pase
       a estado abierto.
   ● Ventana: Tiempo que permanece el componente Circuit Breaker en estado abierto
       antes de intentar nuevas invocaciones.
Saga
Surge como solución al problema del manejo de las transacciones distribuidas. Es un
mecanismo para mantener la consistencia de datos en una arquitectura de microservicio sin
la necesidad de utilizar transacciones distribuidas. Más precisamente, una saga es una
secuencia de transacciones locales donde cada una de esas transacciones cumple con las
propiedades ACID (atomicidad, consistencia, aislamiento y durabilidad). Por transacciones
locales (transacciones que solo manipulan datos de un servicio concreto).

Es necesario definir una saga para cada transacción que quiera actualizar datos de más de
un servicio, y se coordina usando mensajería asíncrona. Si ocurre un error en alguna de las
transacciones intermedias la saga se recupera mediante transacciones compensatorias que
se ejecutan en orden inverso a la secuencia original.

Existen 4 tipos de transacciones:
   ● Read only spets: No necesitan transacciones compensatorias.
   ● Compensables transactions: Son seguidas por transacciones que pueden fallar.
   ● Pivot transaction: Son seguidas por transacciones que no pueden fallar.
   ● Retriable transaction: siempre tienen éxito



Bulkhead
Este patrón permite aislar los componentes de forma que no afecten el sistema entero. Esto
usualmente se realiza limitando la cantidad de llamadas concurrentes a un servicio, lo cual
evita que este se extralimite y falle. Se suele utilizar la analogía de un barco para describir el
patrón: si una parte del barco se daña, se cierran los compartimientos adecuados para
aislar el daño y no hundir el barco entero.

Existen múltiples enfoques para el patrón Bulkhead, ya que en cierta forma es un concepto
abstracto. Otra forma de implementarlo es simplemente escalar horizontalmente, para que
si falla una réplica las otras mantengan la disponibilidad del sistema. También se
implementa limitando los recursos de hardware que puede consumir un servicio.
