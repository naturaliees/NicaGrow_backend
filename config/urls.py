from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from NicaGrow.views import (
    CarritoViewSet,
    CategoriaViewSet,
    CiudadViewSet,
    ClienteViewSet,
    CredencialClienteViewSet,
    CredencialVendedorViewSet,
    DetallePedidoViewSet,
    EstadoViewSet,
    HistorialBusquedaViewSet,
    MetodoEnvioViewSet,
    MetodoPagoViewSet,
    PedidoViewSet,
    ProductoViewSet,
    ResenaViewSet,
    ReporteDetallePedidoViewSet,
    ReporteVentasPorVendedorViewSet,
    VendedorViewSet,
    VentaViewSet,
    login,
    registro_cliente,
    registro_vendedor,
)

router = DefaultRouter()
router.register(r"ciudades", CiudadViewSet, basename="ciudad")
router.register(r"categorias", CategoriaViewSet, basename="categoria")
router.register(r"estados", EstadoViewSet, basename="estado")
router.register(r"metodos-pago", MetodoPagoViewSet, basename="metodo-pago")
router.register(r"metodos-envio", MetodoEnvioViewSet, basename="metodo-envio")
router.register(r"clientes", ClienteViewSet, basename="cliente")
router.register(r"vendedores", VendedorViewSet, basename="vendedor")
router.register(r"productos", ProductoViewSet, basename="producto")
router.register(r"carrito", CarritoViewSet, basename="carrito")
router.register(r"pedidos", PedidoViewSet, basename="pedido")
router.register(r"detalles-pedido", DetallePedidoViewSet, basename="detalle-pedido")
router.register(r"ventas", VentaViewSet, basename="venta")
router.register(r"historial-busqueda", HistorialBusquedaViewSet, basename="historial-busqueda")
router.register(r"resenas", ResenaViewSet, basename="resena")
router.register(r"credenciales-cliente", CredencialClienteViewSet, basename="credencial-cliente")
router.register(r"credenciales-vendedor", CredencialVendedorViewSet, basename="credencial-vendedor")
router.register(r"reportes/detalle-pedidos", ReporteDetallePedidoViewSet, basename="reporte-detalle-pedido")
router.register(r"reportes/ventas-vendedor", ReporteVentasPorVendedorViewSet, basename="reporte-ventas-vendedor")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/auth/login/", login, name="login"),
    path("api/auth/registro-cliente/", registro_cliente, name="registro-cliente"),
    path("api/auth/registro-vendedor/", registro_vendedor, name="registro-vendedor"),
]
