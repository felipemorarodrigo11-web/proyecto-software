Aplicación Empresarial
Una aplicación empresarial (Enterprise Application) se refiere al desarrollo de software
específicamente diseñado para satisfacer las necesidades y procesos de una empresa. Este tipo de
aplicaciones se centra en la gestión de información, automatización de procesos, toma de
decisiones y mejora de la eficiencia operativa dentro de una organización. A grandes rasgos, para
que podamos incluir un sistema en este ámbito, debe cumplir algunas o todas de las siguientes
características:
    ● Manejar persistencia de datos.
    ● Acceder a la información de forma concurrente.
    ● Tener una interfaz gráfica con la que el usuario final pueda interactuar.
    ● En ocasiones estos sistemas deben procesar gran cantidad de datos en lotes (batch
        processing).
    ● Necesidad de integración con otras aplicaciones empresariales.

En el contexto del diseño de software, las aplicaciones empresariales requieren un enfoque
especializado que considere aspectos como:
   ● Escalabilidad: La aplicación empresarial debe ser capaz de manejar un aumento en la carga
       de trabajo sin sacrificar el rendimiento.
   ● Robustez: Debe ser resistente a fallos y capaz de recuperarse de errores de manera
       elegante para mantener la continuidad del negocio.
   ● Modularidad: La arquitectura debe estar compuesta por módulos independientes y
       reutilizables para facilitar el mantenimiento y la evolución del sistema.
   ● Flexibilidad: Debe ser adaptable a los cambios en los requisitos del negocio y las
       tecnologías emergentes sin requerir una reescritura completa.
   ● Seguridad: Es crucial proteger los datos sensibles y garantizar que solo los usuarios
       autorizados puedan acceder a determinadas funcionalidades.

Ejemplos de este tipo de aplicaciones los conocemos todos: seguros, facturación, tiendas online,
contabilidad, CRM, etc. En la mayoría de los casos estos sistemas toman la forma de aplicaciones
Web.


Métricas de rendimiento
Existen varias medidas de rendimiento que debemos tener en cuenta cuando diseñamos e
implementamos este tipo de aplicaciones. Estas medidas formarán además parte de los conocidos
como requerimientos no funcionales, que en ocasiones son tan importantes como los funcionales:

   ●   Tiempo de respuesta (Response time): Es el tiempo que le lleva al sistema procesar una
       petición desde el exterior (invocación a la API, presionar un botón, etc).
●   Capacidad de reacción (Responsiveness): Tiempo que el sistema tarda en reconocer la
    petición. Difiere del anterior en que reconocer la petición no significa enviar la respuesta.
    Esta métrica va enfocada a mejorar la experiencia de usuario, hay que tener en cuenta que
    en aplicaciones web es bueno saber que “se está trabajando en la petición agregando un
    simple reloj de espera o un cargando…”. Si la UI no muestra ningún mensaje a este respecto
    antes de recibir la respuesta, entonces los tiempos de respuesta y la capacidad de reacción
    son iguales.

●   Latencia (Latency): Es el mínimo tiempo requerido para recibir algún tipo de respuesta,
    incluso si el trabajo que hay que hacer es cero. Esta medida está bastante relacionada con
    factores ajenos a nuestra aplicación, como el retraso añadido al realizar llamadas remotas
    si trabajamos en red.
    En general Tiempo de respuesta > Latencia

●   Producción (Throughput): También podría ser traducido como rendimiento, pero en ese
    caso podría confundirse con performance. Es una medida de la cantidad de trabajo que
    nuestro sistema puede hacer en una cantidad determinada de tiempo. Ejemplos pueden ser
    transacciones por segundo si procesamos operaciones, bytes por segundo si copiamos un
    fichero, etc
    En este punto debemos plantearnos si nuestra medida más importante debe ser el tiempo
    de respuesta o producción.

●   Carga (Load): Mide el estrés a que está sometido un sistema, por ejemplo, usuarios
    conectados al mismo tiempo. Esta medida afecta a otras, así por ejemplo, una mayor carga
    puede derivar en tiempos de respuesta más altos.

●   Sensibilidad de carga (Load sensitivity): Mide cómo el tiempo de respuesta se ve afectado
    por la carga. Viene relacionado con el punto anterior, y decimos que un sistema tiene
    menor sensibilidad de carga cuanto mejor soporta los aumentos de carga. El concepto
    degradación (degradation) está relacionado con esto mismo, y así decimos que un sistema
    A se degrada menos que el B si soporta mejor los aumentos de carga.

                               𝑟𝑒𝑛𝑑𝑖𝑚𝑖𝑒𝑛𝑡𝑜 (𝑜 𝑝𝑟𝑜𝑑𝑢𝑐𝑐𝑖ó𝑛)
●   Eficiencia (Efficiency):           𝑟𝑒𝑐𝑢𝑟𝑠𝑜𝑠
    Ejemplo: Un sistema que soporta 30 transacciones por segundo en 2 CPUs es más eficiente
    que uno que soporta 40 en 4 CPUs.

●   Capacidad (Capacity): es una medida de la máxima carga o producción que puede soportar
    un sistema.

●   Escalabilidad (Scalability): Mide la forma en que añadir recursos a un sistema mejora su
    rendimiento. El escenario ideal sería el de un sistema que dobla su rendimiento si doblamos
    los recursos hardware, aunque esto siempre es muy complicado. En términos de
       escalabilidad tenemos dos categorías, escalabilidad vertical (scaling up), en la que
       añadimos más hardware a un servidor, o escalabilidad horizontal (scaling out) en la que
       añadimos más nodos a un cluster.

En general, a la hora de diseñar aplicaciones empresariales deberíamos intentar maximizar la
escalabilidad, ya que de esta forma tendremos una gran flexibilidad para ajustar otras medidas.



Los patrones
Los patrones en el desarrollo de software son soluciones probadas y documentadas a problemas
comunes que surgen durante el diseño y la implementación de software. Estos patrones
representan las mejores prácticas y enfoques para abordar situaciones recurrentes de manera
efectiva y eficiente. Al aplicar patrones en el desarrollo de software, los desarrolladores pueden
aprovechar la experiencia acumulada y seguir un enfoque estructurado para resolver problemas
específicos.

Los patrones en el desarrollo de software pueden abarcar diferentes áreas, como el ciclo de vida
del desarrollo de software, el diseño de la arquitectura, la implementación de funcionalidades, la
optimización del rendimiento y la seguridad.

Muchos de estos patrones son la piedra fundamental de los frameworks actuales, como es el caso
de patrones: Modelo-Vista-Controlador (MVC), Singleton, Factory Method, etc.

En una aplicación empresarial encontramos patrones que se aplican en las distintas divisiones de
su estructura.


Patrones domain logic
Bajo este grupo se encuentran patrones que sirven para organizar el procesamiento de una lógica
de negocio (Capa lógica de aplicación / Capa de negocio / Capa de Dominio) determinada.

La lógica de negocio es el componente más importante, es el corazón de la aplicación, en ella se
programa las reglas comerciales y el flujo de trabajo del mundo real. Las reglas comerciales
describen las operaciones y restricciones que se aplica a una organización. El flujo de trabajo
consta de las tareas, los pasos de procedimiento, la información de entrada y salida requerida y las
herramientas necesarias para cada paso de ese procedimiento.

Si la capa de dominio es muy compleja, es decir tiene un montón de métodos con lógica de negocio
podemos agregar la capa de servicio, que es una capa delgada que sirve como fachada y envuelve
la capa de dominio, lo cual se encarga del flujo de operaciones, coo. En esta capa se puede usar
patrones como:
   ●   Domain Model: Consiste en encapsular lógica de negocio en los objetos de dominio. Hoy
       en día, al utilizar ORM (como Hibernate, SQLAlchemy, Doctrine - dependiendo el lenguaje)
       lo normal es crear POJO’s como estructuras planas sin lógica asociada.
   ●   Table Module: Organiza la lógica de negocio en una clase por tabla de base de datos.
       Mientras que en Domain Model tenemos una instancia por registro de BDD, en este patrón
       tendríamos una instancia por tabla.
   ●   Service layer: Sirve como se mencionó más arriba, es un “wrapper (envoltorio)” para el
       Domain Model. Expone las operaciones que se pueden hacer en el back end para su uso
       por el front end, realiza labores de coordinación, etc.

Desde la perspectiva actual, el enfoque preferido es Domain Model + Service Layer, siendo el
Domain Model una capa de estructuras de datos sin más. Por supuesto, para persistir dichas
estructuras tendremos que utilizar Patrones de acceso y estructuración de datos.



Patrones de acceso y estructuración de datos
En la capa de Acceso a Datos los procedimientos se encargan de almacenar u obtener datos desde
un almacén de datos, como una base de datos, un servicio externo o un archivo plano. Esta capa
también es conocida como capa de persistencia o capa de integración.
Muchos de los patrones agrupados en esta sección han sido agregados con la aparición de todo
tipo de frameworks; en realidad es que dichos frameworks implementan varios de estos
patrones. En ella podemos utilizar patrones como:
    ● Unit of Work: Es un objeto que encapsula los objetos / acciones afectados por una
        transacción de negocio (Business Transaction), y se encarga de ejecutar los commits y
        resolver problemas de concurrencia. En un ORM una Unit of Work sería una transacción.

   ●   Identity Map: Asegura que un objeto es transferido desde base de datos una sola vez en
       una transacción, almacenando en un mapa (id=>object), a modo de caché. Esto es un poco
       lo que ocurre en cualquier ORM cuando cargamos un objeto en una sesión y luego
       volvemos a cargarlo (que se cargará desde la sesión, sin ir a base de datos).

   ●   Lazy Load: Consiste en crear un objeto que no contiene toda la información que realmente
       expone, cargándola bajo demanda.

   ●   Query object: Encapsula una query a BDD.

   ●   Repository: Facilita la gestión de entidades de datos al proporcionar una interfaz común
       para acceder a los datos, independientemente de cómo se persistan realmente en la base
       de datos

Además de estos patrones existe la creación de una clave única para nuestros objetos (Identity
Field), la creación de asociaciones entre objetos (Foreign Key Mapping, Association Table
Mapping), o las diferentes estrategias para modelar un grupo de objetos de dominio y sus tablas
asociadas cuando existe herencia en los objetos de dominio. Todos estos patrones es mejor
adaptarlos a la tecnología de acceso a datos concreta que utilicemos, aplicando las soluciones
expuestas en cada framework.


Patrones de Presentación (Web Presentation Patterns)
Todos los frameworks web que nos hacen la vida tan fácil a la hora de desarrollar utilizan al menos
uno de estos patrones:

   ●   Model View Controller (MVC): Es un patrón de diseño que separa la presentación de la
       información de la lógica de negocios y los datos. Divide la aplicación en tres partes:
           ○ Modelo: Representa la información de la aplicación y la lógica de negocios. Es la
               capa que se encarga de almacenar, recuperar y manipular los datos.
           ○ Vista: Es la interfaz de usuario de la aplicación. Se encarga de mostrar la
               información al usuario y recibir sus acciones.
           ○ Controlador: Es el intermediario entre el modelo y la vista. Se encarga de procesar
               las acciones del usuario y actualizar la vista en función de los cambios en el modelo.
           ○ Beneficios de usar MVC:
                    ■ Separación de responsabilidades: MVC separa la lógica de la presentación,
                         lo que facilita el desarrollo y mantenimiento de la aplicación.
                    ■ Reutilización: Los componentes de MVC pueden ser reutilizados en otras
                         aplicaciones.
                    ■ Flexibilidad: MVC es un patrón flexible que se puede adaptar a diferentes
                         tipos de aplicaciones.
   ●   Front Controller: Se trata de un controlador que maneja todas las peticiones (requests) de
       una aplicación web.
   ●   Page Controller: Encapsula en un objeto toda la lógica que recoge las peticiones para una
       página o acción determinada.
   ●   Application Controller: Patrón similar a Front Controller, pero que además maneja el flujo
       de la navegación en nuestra aplicación, es decir, actúa como un punto central de control
       para toda la aplicación. Es responsable de inicializar la aplicación, manejar las solicitudes y
       finalizar la aplicación.
   ●   Template View: Es un patrón de presentación, como su nombre lo indica es una plantilla
       HTML a rellenar.
       Ejemplos de Template View son: Blade (Laravel), Jinja2 (Flask), Theamleaf(Spring
       Framework)
Patrones de Distribución (Distribution Patterns)
Las llamadas remotas a sistemas o procesos siempre son costosas, por mucho que se evolucione el
hardware o las velocidades de conexión. Para minimizar el impacto de estas llamadas tenemos dos
patrones:

   ●   Remote Facade: Las llamadas remotas suelen ser costosas en términos de rendimiento
       debido a la latencia de la red y la sobrecarga de la serialización/deserialización de datos.
       Este patrón tiene como objetivo minimizar el número de conexiones / peticiones remotas
       de objetos distribuidos en una red.
   ●   Data Transfer Object (DTO): Como su propio nombre bien indica, encapsula un conjunto
       de datos para su transferencia. Viene a ser el complemento a Remote Facade cuando
       necesitamos devolver un conjunto de datos, de forma que en lugar de invocar varios
       getters, hacemos una sola llamada que nos traerá de vuelta toda la información.



Bibliografía:
   ●   Patterns of Enterprise Application Architecture - Martín Fowler
   ●   Página de Martin Fowler:
          ○ Template View
          ○ Front Controller
          ○ Page Controller
