# Proyecto Obligatorio – Base de Datos 1 (UCU, 2024)

## 📌 Descripción

Este proyecto fue desarrollado como **obligatorio de la materia Base de Datos 1 (UCU, segundo semestre 2024)**.
El objetivo es implementar un sistema administrativo para una **escuela de deportes de nieve**, que gestiona actividades (snowboard, ski y moto de nieve), instructores, alumnos, turnos, alquiler de equipamiento y reportes de gestión.

El sistema se ejecuta en **consola** y se conecta a una **base de datos MySQL** desplegada en contenedor Docker.

---

## ⚙️ Tecnologías utilizadas

* **Python**
* **MySQL (Docker)**
* Librerías principales:

  * `bcrypt` → encriptación de contraseñas
  * `questionary` → menús interactivos en consola
  * `subprocess`, `os`, `platform` → utilidades del sistema

---

## 🚀 Funcionalidades implementadas

* **ABM de instructores, alumnos, turnos y actividades**
* **Gestión de clases** (individuales y grupales)
* **Alquiler de equipamiento** (con impacto en el costo de las clases)
* **Validaciones de reglas de negocio**, por ejemplo:

  * Un alumno no puede estar en dos clases en el mismo turno.
  * Un instructor no puede dictar dos clases en paralelo.
* **Reportes administrativos**:

  * Actividades que más ingresos generan (incluyendo alquileres).
  * Actividades con más alumnos.
  * Turnos con más clases dictadas.
* **Login con credenciales** y gestión de usuarios (alumnos, instructores, administradores).

---

## 📂 Estructura del repositorio

```
OBLIGATORIO/
│── db/                  # Conexión a la base de datos
│   └── db_connection.py
│
│── functions/           # Funcionalidades principales del sistema
│   ├── actividades/
│   ├── alumnos/
│   ├── administradores/
│   ├── clases/
│   ├── instructores/
│   ├── login/
│   └── turnos/
│
│── config.py            # Configuración de la BD
│── docker-compose.yml   # Contenedor con MySQL
│── main.py              # Punto de entrada del sistema
│── seed.py              # Script para poblar la BD
│
└── docs/                # Informe y instructivo de uso
    ├── INFORME.pdf      
    ├── INSTRUCTIVO.pdf
```

---

## 🛠️ Instalación y ejecución

1. **Clonar el repositorio**

   ```bash
   git clone https://github.com/MatiasJorda/Proyecto-Base-Datos.git
   cd Proyecto-Base_Datos/OBLIGATORIO
   ```

2. **Levantar la base de datos en Docker**

   ```bash
   docker-compose up -d
   ```

3. **Crear la BD y poblarla con datos iniciales**

   ```bash
   python seed.py
   ```

   En la consola, usar las flechas para seleccionar la opción **“Todo”**. Instalará todas las dependencias necesarias

4. **Ejecutar el sistema**

   ```bash
   python main.py
   ```

---

## 📖 Documentación

En la carpeta `/docs` se incluyen:

* **Instructivo** para correr la aplicación.
* **Informe del proyecto** con fundamentación de decisiones de diseño, mejoras implementadas y bitácora de desarrollo.

---

## 👨‍💻 Autores

Proyecto desarrollado por Matías Jordá(Yo), @joaquinbatser, Mercedes Barrutia y Avril Athaides. **Universidad Católica del Uruguay (UCU)**, curso **Base de Datos 1 – 2024**.

