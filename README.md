# EcoTech · Gestión de empleados y horas por proyecto

Aplicación de consola en Python, con programación orientada a objetos por capas, para gestionar empleados, departamentos, proyectos y registro de horas. Incluye revisión de horas por un administrador, cierre de proyectos y consulta de la UF con respaldo local.

---

## Funcionalidades

**Acceso y roles**
- **Inicio de sesión** con contraseña cifrada (hash bcrypt) y un máximo de 3 intentos por ejecución.
- **Dos roles:** `admin` y `empleado`. Cada uno ve un menú distinto, y los permisos se comprueban también en la capa de servicios, no solo ocultando opciones.
- Solo el administrador crea cuentas; las cuentas nuevas quedan con rol `empleado`.

**Procesos de la Unidad 4**
- **Registro de horas (empleado):** solo en proyectos activos donde está asignado. Todo registro nuevo queda **pendiente**.
- **Revisión de horas (administrador):** aprueba o rechaza registros pendientes. El rechazo exige motivo. Se guarda quién revisó y cuándo. El administrador no puede revisar sus propios registros.
- **Corrección (empleado):** corrige solo sus registros rechazados de proyectos activos; al corregir, vuelven a pendiente. Un registro aprobado no se puede modificar.
- **Cierre de proyecto (administrador):** pide confirmación y se rechaza si hay registros pendientes. Un proyecto cerrado bloquea registrar, corregir y revisar; las consultas siguen disponibles.
- **Resumen de horas aprobadas** por empleado y total del proyecto (los rechazados no suman).

**Funciones heredadas (solo administrador)**
- CRUD de empleados y departamentos, asignación de departamento y reportes.

**API con respaldo local**
- Consulta de la **UF** en `https://api.boostr.cl/economy/indicators.json`.
- Solo el administrador actualiza desde Internet; el empleado consulta el último dato guardado.
- Si la API falla, se muestra el último valor guardado en la base de datos, indicando que viene del respaldo.

**Base de datos**
- **Dos motores:** SQLite o MySQL, elegidos desde `.env` sin cambiar el código.
- **Semillas** reproducibles que se pueden cargar varias veces sin duplicar datos.

## Tecnologías

| Herramienta | Uso |
| --- | --- |
| Python 3.10 o superior | Lenguaje del proyecto |
| SQLite | Base de datos en un archivo local (incluida en Python) |
| MySQL / MariaDB | Base de datos en servidor (XAMPP o Wamp) |
| PyMySQL | Conexión a MySQL |
| python-dotenv | Lectura de la configuración desde `.env` |
| bcrypt | Hash seguro de contraseñas |
| requests | Consulta HTTP a la API de indicadores |

---

## Instalación

```bash
git clone https://github.com/matyiriarte/proyecto-poo_i.git
cd proyecto-poo_i

python -m venv .venv
.venv\Scripts\activate          # Windows (PowerShell)
# source .venv/bin/activate     # Linux / macOS / Git Bash

python -m pip install -r requirements.txt
copy .env.example .env          # en Linux/macOS: cp .env.example .env
```

En los equipos de laboratorio con Windows se puede usar `py` en lugar de `python`.

### Configurar `.env`

`SEMILLA_CLAVE` es la contraseña de las cuentas de prueba que crean las semillas. Cámbiala por una propia (mínimo 6 caracteres). El archivo `.env` nunca se sube al repositorio.

**SQLite** (por defecto):

```
DB_ENGINE=sqlite
DB_NAME=ecotech.db
SEMILLA_CLAVE=una_clave_de_prueba
```

**MySQL** con XAMPP o Wamp:

1. Encender **MySQL** en el panel de XAMPP/Wamp.
2. En `http://localhost/phpmyadmin`, pestaña SQL:
   ```sql
   CREATE DATABASE ecotech CHARACTER SET utf8mb4;
   ```
3. En `.env`:
   ```
   DB_ENGINE=mysql
   DB_HOST=localhost
   DB_PORT=3306
   DB_NAME=ecotech
   DB_USER=root
   DB_PASSWORD=
   SEMILLA_CLAVE=una_clave_de_prueba
   ```

Las tablas se crean automáticamente al ejecutar las semillas o el programa. La base de datos se crea en la carpeta desde donde se ejecuta, por eso conviene ejecutar siempre desde la raíz del proyecto.

## Uso

Desde la carpeta raíz del proyecto:

```bash
python src/semillas.py   # crea tablas y datos de prueba
python src/main.py
```

### Cuentas de prueba

Todas usan la contraseña definida en `SEMILLA_CLAVE`. La contraseña no se muestra al escribirla.

| Usuario | Empleado | Rol |
| --- | --- | --- |
| `admin` | Carla Reyes | Administrador |
| `ana` | Ana Torres | Empleado |
| `luis` | Luis Soto | Empleado |
| `marta` | Marta Díaz | Empleado |

### Menús

```
ACCESO: 1 Iniciar sesión · 0 Salir
├── ADMINISTRADOR
│   ├── 1 Empleados ...................... CRUD y asignación de departamento
│   ├── 2 Departamentos .................. CRUD
│   ├── 3 Reportes
│   ├── 4 Proyectos, resumen y cierre .... listar, crear, asignar, ver asignados, resumen, cerrar
│   ├── 5 Revisión de horas .............. ver pendientes, aprobar, rechazar con motivo
│   ├── 6 Crear cuenta de usuario
│   ├── 7 Ver UF guardada
│   ├── 8 Actualizar UF desde la API
│   └── 0 Cerrar sesión
└── EMPLEADO
    ├── 1 Mi ficha
    ├── 2 Registrar horas
    ├── 3 Mis registros (estado, motivo y última revisión)
    ├── 4 Corregir registro rechazado
    ├── 5 Ver UF
    └── 0 Cerrar sesión
```

---

## Arquitectura

El código está separado en capas; cada una tiene una sola responsabilidad.

| Capa | Carpeta | Responsabilidad |
| --- | --- | --- |
| Dominio | `src/dominio/` | Clases del problema y sus reglas de validación. No conoce la base de datos ni la consola. |
| Persistencia | `src/persistencia/` | Conexión, creación de tablas y DAO con todo el SQL (parametrizado). |
| Servicios | `src/servicios/` | Permisos, reglas de negocio, autenticación y consulta a la API. |
| Presentación | `src/presentacion/` | Menús de consola: piden datos, muestran resultados y manejan errores sin detalles internos. |

```
proyecto-poo_i/
├── docs/
│   └── UML_base_v1.md            # UML y decisiones de diseño de unidades anteriores
├── src/
│   ├── dominio/
│   │   ├── empleado.py           # Empleado: validación de nombre y correo
│   │   ├── departamento.py       # Departamento: colección de empleados
│   │   ├── reporte.py            # ReporteEmpleados y ReportePorDepartamento
│   │   ├── usuario.py            # Usuario: cuenta con rol, vinculada a un empleado
│   │   ├── proyecto.py           # Proyecto: estado activo / cerrado
│   │   ├── registro_tiempo.py    # RegistroTiempo: pendiente / aprobado / rechazado
│   │   └── indicador.py          # Indicador: dato de la API validado
│   ├── persistencia/
│   │   ├── conexion.py           # abre SQLite o MySQL según .env
│   │   ├── crear_bd.py           # crea todas las tablas en ambos motores
│   │   ├── empleado_dao.py
│   │   ├── departamento_dao.py
│   │   ├── usuario_dao.py
│   │   ├── proyecto_dao.py       # proyectos y asignaciones
│   │   ├── registro_tiempo_dao.py
│   │   └── indicador_dao.py      # respaldo local de la UF
│   ├── servicios/
│   │   ├── permisos.py           # exigir_sesion, exigir_admin
│   │   ├── autenticacion.py      # crear_hash, registrar_usuario, autenticar
│   │   ├── gestion_horas.py      # reglas de registro, revisión, corrección y cierre
│   │   ├── api_indicadores.py    # consulta HTTP y transformación del JSON
│   │   └── indicadores.py        # permisos y respaldo local de la UF
│   ├── presentacion/
│   │   ├── comun.py              # ejecutar() con manejo de errores y entradas validadas
│   │   ├── menu_usuario.py       # pantalla de acceso y crear cuenta
│   │   ├── menu_principal.py     # menú por rol
│   │   ├── menu_horas.py         # menú del empleado
│   │   ├── menu_proyectos.py     # proyectos, revisión y cierre
│   │   ├── menu_indicadores.py   # UF
│   │   ├── menu_empleado.py
│   │   ├── menu_departamento.py
│   │   └── menu_reportes.py
│   ├── semillas.py
│   └── main.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

### Modelo de datos

| Tabla | Columnas principales | Restricciones |
| --- | --- | --- |
| `departamento` | `id`, `nombre` | PK, `nombre` UNIQUE |
| `empleado` | `id`, `nombre`, `correo`, `departamento_id` | PK, `correo` UNIQUE, FK a `departamento` (puede ser nula) |
| `usuario` | `id`, `empleado_id`, `nombre_usuario`, `password_hash`, `rol` | PK, FK a `empleado` UNIQUE, `nombre_usuario` UNIQUE, CHECK `rol` |
| `proyecto` | `id`, `nombre`, `estado` | PK, `nombre` UNIQUE, CHECK `estado` (activo / cerrado) |
| `asignacion` | `proyecto_id`, `empleado_id` | PK compuesta, FK a `proyecto` y `empleado` |
| `registro_tiempo` | `id`, `empleado_id`, `proyecto_id`, `fecha`, `horas`, `descripcion`, `estado`, `motivo_rechazo`, `revisado_por`, `fecha_revision` | FK compuesta a `asignacion`, FK `revisado_por` a `usuario`, CHECK de horas (0 a 24), estado y motivo obligatorio si está rechazado |
| `indicador` | `codigo`, `fecha`, `valor` | PK compuesta (`codigo`, `fecha`), CHECK `codigo` y `valor > 0` |

---

## Conceptos de POO aplicados

- **Encapsulamiento:** los atributos se modifican mediante `@property` y cada setter valida antes de guardar. El estado de `RegistroTiempo` es de solo lectura: solo cambia con `aprobar()`, `rechazar()` o `corregir()`.
- **Asociación:** un `Departamento` tiene 0 o muchos `Empleado`; un `RegistroTiempo` pertenece a un empleado asignado a un proyecto y guarda quién lo revisó.
- **Herencia y polimorfismo:** `ReportePorDepartamento` hereda de `ReporteEmpleados` y redefine `generar()`.
- **Asociación, no herencia, entre Usuario y Empleado:** una cuenta pertenece a un empleado; no *es* un empleado.
- **Separación de responsabilidades:** el JSON de la API se transforma en un `Indicador` validado antes de guardarlo; el adaptador HTTP no decide permisos ni guarda datos.

## Seguridad

- Contraseñas guardadas **solo como hash bcrypt**; se piden con `getpass` sin mostrarlas.
- **Consultas parametrizadas** en todos los DAO, para evitar inyección SQL.
- **Autorización en cada operación** (`servicios/permisos.py` y `gestion_horas.py`); los menús heredados también exigen administrador.
- Las operaciones del empleado usan siempre el empleado de la sesión: nadie registra ni corrige horas por otro.
- El mismo mensaje para usuario inexistente y clave incorrecta, y máximo 3 intentos por ejecución.
- La clave de las cuentas de prueba sale de `SEMILLA_CLAVE` en `.env`, no del código.
- `.env`, las bases locales (`*.db`) y `errores.log` están excluidos del repositorio.

## Manejo de errores

| Situación | Respuesta del programa |
| --- | --- |
| Dato inválido | Se vuelve a pedir el campo, con el motivo |
| Operación sin permiso | "Acceso denegado: …" sin modificar la base de datos |
| Regla de negocio incumplida (proyecto cerrado, pendientes al cerrar, etc.) | "No se pudo realizar: …" con el motivo |
| Dato duplicado o en uso (restricción de BD) | Mensaje claro, sin detalles técnicos |
| Base de datos no disponible | "No se pudo completar la operación…", sin anunciar éxito |
| API de la UF no disponible | Se muestra el último dato guardado (respaldo local) |

El detalle técnico de cada error queda registrado en `errores.log`.

## Semillas

`python src/semillas.py` crea las tablas y carga datos ficticios: 3 departamentos, 4 empleados, 4 cuentas (1 administrador y 3 empleados), 2 proyectos con sus asignaciones y 7 registros de horas en distintos estados. Antes de insertar consulta la base de datos y solo agrega lo que falta, por lo que puede ejecutarse varias veces sin duplicar registros:

```
Registros de horas: 7 creados.     ← primera ejecución
Registros de horas: 0 creados.     ← segunda ejecución
```

---

## Pruebas realizadas

Probado con SQLite y con MySQL (XAMPP).

| Caso | Esperado | Observado |
| --- | --- | --- |
| Empleado intenta aprobar un registro | Rechazo sin cambios en la BD | "Acceso denegado: Solo el administrador…" |
| Rechazo sin motivo | Se pide el motivo | "El motivo del rechazo debe tener entre 5 y 200 caracteres." |
| Rechazo con motivo | Se guarda estado, motivo, revisor y fecha | Datos recuperados desde la BD |
| Corrección de un registro rechazado | Vuelve a pendiente | "Registro corregido y reenviado: queda pendiente de revisión." |
| Empleado corrige un registro aprobado | Rechazo | "Ese ID no está en la lista…" |
| Cierre con registros pendientes | Rechazo, el proyecto sigue activo | "No se puede cerrar: hay 1 registro(s) pendiente(s)." |
| Cierre sin pendientes | Proyecto cerrado y resumen | Resumen con solo horas aprobadas |
| Registrar o corregir en proyecto cerrado | Bloqueado | El proyecto ya no aparece como opción |
| Empleado abre un menú de administrador | Rechazo | "Acceso denegado: …" |
| Actualizar UF con la API disponible | Dato guardado, origen API | "UF al AAAA-MM-DD: $… (actualizado desde la API)" |
| Actualizar UF con la API caída | Último dato guardado | "(respaldo local)" |
| Semillas dos veces | Sin duplicados | "0 creados" en la segunda ejecución |

## Documentación

- UML y decisiones de diseño de unidades anteriores: [`docs/UML_base_v1.md`](docs/UML_base_v1.md).
- Los diagramas actualizados (BPMN, casos de uso, modelo de BD y UML de clases), los requerimientos y la tabla de pruebas completa están en la ficha técnica entregada.
