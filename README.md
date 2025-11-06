# GASTRO ADMIN — MASSACRE STUDIO

**Gastro Admin** es un proyecto de **gestión inteligente** para restaurantes.  
Incluye: Productos, Ventas (carrito y factura), Cliente con **cédula**, **métodos de pago** (efectivo, tarjeta, transferencia), y **Cierres** (diario/mensual) con top productos. Estilo **blanco + naranja**, botones flotantes y animaciones.

**Creador:** MASSACRE STUDIO – Ing. Marlon Gutierrez

## Instalación rápida

```bash
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/Mac
# source venv/bin/activate

pip install -r requirements.txt
python manage.py makemigrations core
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
