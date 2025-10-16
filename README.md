
Proyecto unificado (Login + CRUD)
--------------------------------
Instrucciones rápidas:

1. Crear la base de datos y tablas (usa el archivo `init_db.sql`):
   - Base de datos: `unified_app_db` (o cambia DB_NAME en variables de entorno)
   - Tablas: `usuarios` y `items`

2. Ajusta las credenciales de la base de datos en variables de entorno:
   - DB_HOST, DB_USER, DB_PASS, DB_NAME
   - Opcional: FLASK_SECRET

3. Instala dependencias:
   pip install -r requirements.txt

4. Ejecuta:
   flask run
   o
   python app.py

Notas:
- Sistema de autenticación sencillo: compara password en texto plano (facilitar testing).
  Para producción, usa hashing (bcrypt) y HTTPS.
