from django.contrib import admin

from .models import (
    Carrito,
    Categoria,
    Ciudad,
    Cliente,
    DetallePedido,
    Estado,
    HistorialBusqueda,
    MetodoEnvio,
    MetodoPago,
    Pedido,
    Producto,
    Resena,
    Vendedor,
    Venta,
)

admin.site.register(Ciudad)
admin.site.register(Categoria)
admin.site.register(Carrito)
admin.site.register(Estado)
admin.site.register(MetodoPago)
admin.site.register(MetodoEnvio)
admin.site.register(Cliente)
admin.site.register(Vendedor)
admin.site.register(Producto)
admin.site.register(Pedido)
admin.site.register(DetallePedido)
admin.site.register(Venta)
admin.site.register(HistorialBusqueda)
admin.site.register(Resena)
