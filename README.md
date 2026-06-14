# NicaGrow API

API REST independiente para la base de datos `Nicagrow_`, creada con Django REST Framework siguiendo el formato del proyecto de referencia.

## Instalacion

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edita `.env` con tus credenciales de SQL Server.

## Ejecutar

```powershell
python manage.py runserver 127.0.0.1:8000
```

## Endpoints principales

- `POST /api/auth/registro-cliente/`
- `POST /api/auth/registro-vendedor/`
- `POST /api/auth/login/`
- `GET|POST /api/clientes/`
- `GET|POST /api/vendedores/`
- `GET|POST /api/productos/`
- `GET|POST /api/pedidos/`
- `POST /api/pedidos/{id}/agregar_producto/`
- `GET /api/reportes/detalle-pedidos/`
- `GET /api/reportes/ventas-vendedor/`

## Nota

Los modelos usan `managed = False` porque la base de datos ya fue creada con tu script de SQL Server.
