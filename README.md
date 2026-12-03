
# Base temporal para readme.


## Requisitos

- Python 3.10 o superior
- Para MariaDB: XAMPP (phpMyAdmin)

## Instalación y ejecución

1. Clonar el repositorio y entrar a la carpeta del proyecto:
```bash
git clone https://github.com/jean122333/ViajesAventura.git
cd ViajesAventura
```

2. Instalar las dependencias:
```bash
pip install -r requirements.txt
```

3. Crear el archivo `.env` a partir de la plantilla:
```bash
cp env.example .env        # en Git Bash
copy .env.example .env      # en CMD de Windows
```

# PYTHONPATH=src python src/persistencia/crear_bd.py

4. Elegir el motor en `.env`.


MariaDB (iniciar MySQL desde XAMPP antes de ejecutar):
```
DB_ENGINE=mariadb
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=ViajesAventura
```
En los PC de la universidad el puerto puede ser 3307 en vez de 3306: revisar en el panel de XAMPP.

5. Comprobar la conexión (opcional, indica qué corregir si falla):
```bash
python src/diagnostico.py
```

6. Cargar los datos de prueba y crear las cuentas "admin", "ana" y "luis" (pide una
   contraseña por cuenta; se puede ejecutar más de una vez sin duplicar ni cambiar cuentas):
```bash
python src/semilla_bd.py
```

7. Ejecutar el programa (pide usuario y contraseña antes de mostrar el menú):
```bash
python src/main.py
```
