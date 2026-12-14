# GFP — Gestión Financiera Personal

Aplicación web de gestión financiera personal desarrollada con **Python**, **Flask**, **SQLite** y **SQLAlchemy**, 
estructurada mediante **Blueprints** y con interfaz en **HTML**, **CSS**, **Bootstrap** y **Jinja**.

## Características principales

- **Autenticación y seguridad:** registro, inicio de sesión, recuperación de contraseña, control de acceso a rutas, aislamiento de datos por usuario y protección CSRF.
- **Gestión de ingresos y gastos:** alta, edición y eliminación de movimientos, soporte para movimientos recurrentes y categorías propias por usuario (con activación/desactivación).
- **Resumen y análisis:** consulta por mes y año, gráficos interactivos con Chart.js, comparación frente al mes anterior, análisis de consumo entre semana vs. fin de semana, gastos hormiga y frecuencia por categoría.
- **Exportaciones:** generación de reportes en PDF y Excel.

## Estructura del proyecto

- `app/` — Blueprints, rutas, formularios, templates HTML y archivos estáticos (`css/`, `js/`, `img/`).
- `models/` — Modelos de base de datos con SQLAlchemy (`Usuario`, `Categoria`, `Gasto`, `Ingreso`, etc.).
- `repositorios/` — Acceso a datos y repositorio genérico.
- `servicios/` — Lógica de negocio, cálculos financieros, recurrencias, exportación y correo.
- `validaciones/` — Reglas de validación de datos.
- `test/` — Pruebas del proyecto.

## Instalación y ejecución local

1. Clonar el repositorio y entrar a la carpeta del proyecto:
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd gestionFinanciera

```

2. Crear y activar un entorno virtual:
```bash
python -m venv venv
venv\Scripts\activate

```


3. Instalar dependencias:
```bash
pip install -r requirements.txt

```


4. Configurar las variables de entorno en un archivo `.env` en la raíz (sin subirlo al repositorio):
```env
SECRET_KEY=tu_clave_secreta
GMAIL_EMAIL=tu_correo@ejemplo.com
GMAIL_APP_PASSWORD=tu_contraseña_de_aplicacion

```


5. Ejecutar la aplicación:
```bash
python main.py

```