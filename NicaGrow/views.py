from django.contrib.auth.hashers import check_password, make_password
from django.db import connection, transaction
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet
from rest_framework_simplejwt.tokens import RefreshToken
import base64

from .models import (
    Carrito,
    Categoria,
    Ciudad,
    Cliente,
    CredencialCliente,
    CredencialVendedor,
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
    VwDetallePedidos,
    VwVentasPorVendedor,
)
from .serializers import (
    AgregarProductoPedidoSerializer,
    CarritoSerializer,
    CategoriaSerializer,
    CiudadSerializer,
    ClienteSerializer,
    CredencialClienteSerializer,
    CredencialVendedorSerializer,
    DetallePedidoSerializer,
    EstadoSerializer,
    HistorialBusquedaSerializer,
    LoginSerializer,
    MetodoEnvioSerializer,
    MetodoPagoSerializer,
    PedidoSerializer,
    ProductoSerializer,
    RegistroClienteSerializer,
    RegistroVendedorSerializer,
    ResenaSerializer,
    VendedorSerializer,
    VentaSerializer,
    VwDetallePedidosSerializer,
    VwVentasPorVendedorSerializer,
)


def crear_tokens(id_usuario, correo, rol):
    refresh = RefreshToken()
    refresh["id"] = id_usuario
    refresh["correo"] = correo
    refresh["rol"] = rol
    return {
        "refresh": str(refresh),
        "access": str(refresh.access_token),
    }


def password_valida(password_enviado, password_guardado):
    if password_guardado.startswith(("pbkdf2_", "argon2$", "bcrypt")):
        return check_password(password_enviado, password_guardado)
    return password_enviado == password_guardado


@api_view(["POST"])
@permission_classes([AllowAny])
def login(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    correo = serializer.validated_data["Correo"]
    contrasena = serializer.validated_data["Contrasena"]

    credencial_cliente = (
        CredencialCliente.objects.select_related("IdCliente")
        .filter(CorreoCliente=correo)
        .first()
    )
    if credencial_cliente and password_valida(contrasena, credencial_cliente.Contrasena):
        cliente = credencial_cliente.IdCliente
        return Response({
            "rol": "cliente",
            "usuario": ClienteSerializer(cliente).data,
            "tokens": crear_tokens(cliente.Id, cliente.Correo, "cliente"),
        })

    credencial_vendedor = (
        CredencialVendedor.objects.select_related("IdVendedor")
        .filter(CorreoVendedor=correo)
        .first()
    )
    if credencial_vendedor and password_valida(contrasena, credencial_vendedor.Contrasena):
        vendedor = credencial_vendedor.IdVendedor
        return Response({
            "rol": "vendedor",
            "usuario": VendedorSerializer(vendedor).data,
            "tokens": crear_tokens(vendedor.Id, vendedor.Correo, "vendedor"),
        })

    return Response({"detail": "Credenciales invalidas."}, status=status.HTTP_401_UNAUTHORIZED)


@api_view(["POST"])
@permission_classes([AllowAny])
def registro_cliente(request):
    serializer = RegistroClienteSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    with transaction.atomic():
        cliente = Cliente.objects.create(
            Nombre=data["Nombre"],
            Apellidos=data["Apellidos"],
            Correo=data["Correo"],
            Telefono=data["Telefono"],
            FNacimiento=data["FNacimiento"],
            IdCiudad=data["IdCiudad"],
        )
        CredencialCliente.objects.create(
            IdCliente=cliente,
            Contrasena=make_password(data["Contrasena"]),
            CorreoCliente=cliente.Correo,
        )

    return Response({
        "rol": "cliente",
        "usuario": ClienteSerializer(cliente).data,
        "tokens": crear_tokens(cliente.Id, cliente.Correo, "cliente"),
    }, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([AllowAny])
def registro_vendedor(request):
    serializer = RegistroVendedorSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    data = serializer.validated_data

    with transaction.atomic():
        vendedor = Vendedor.objects.create(
            Nombre=data["Nombre"],
            Apellidos=data["Apellidos"],
            NombreNegocio=data["NombreNegocio"],
            Correo=data["Correo"],
            Telefono=data["Telefono"],
            FNacimiento=data["FNacimiento"],
            IdCiudad=data["IdCiudad"],
        )
        CredencialVendedor.objects.create(
            IdVendedor=vendedor,
            Contrasena=make_password(data["Contrasena"]),
            CorreoVendedor=vendedor.Correo,
        )

    return Response({
        "rol": "vendedor",
        "usuario": VendedorSerializer(vendedor).data,
        "tokens": crear_tokens(vendedor.Id, vendedor.Correo, "vendedor"),
    }, status=status.HTTP_201_CREATED)


class CiudadViewSet(ModelViewSet):
    queryset = Ciudad.objects.all().order_by("Ciudad")
    serializer_class = CiudadSerializer


class CategoriaViewSet(ModelViewSet):
    queryset = Categoria.objects.all().order_by("Categoria")
    serializer_class = CategoriaSerializer


class EstadoViewSet(ModelViewSet):
    queryset = Estado.objects.all().order_by("TipoEstado")
    serializer_class = EstadoSerializer


class MetodoPagoViewSet(ModelViewSet):
    queryset = MetodoPago.objects.all().order_by("Metodo")
    serializer_class = MetodoPagoSerializer


class MetodoEnvioViewSet(ModelViewSet):
    queryset = MetodoEnvio.objects.all().order_by("MetodoEnvio")
    serializer_class = MetodoEnvioSerializer


class ClienteViewSet(ModelViewSet):
    queryset = Cliente.objects.select_related("IdCiudad").all().order_by("Id")
    serializer_class = ClienteSerializer


class VendedorViewSet(ModelViewSet):
    queryset = Vendedor.objects.select_related("IdCiudad").all().order_by("Id")
    serializer_class = VendedorSerializer


class ProductoViewSet(ModelViewSet):
    queryset = Producto.objects.select_related("IdVendedor", "IdCategoria").all().order_by("Id")
    serializer_class = ProductoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        vendedor = self.request.query_params.get("vendedor")
        categoria = self.request.query_params.get("categoria")
        busqueda = self.request.query_params.get("buscar")

        if vendedor:
            queryset = queryset.filter(IdVendedor=vendedor)
        if categoria:
            queryset = queryset.filter(IdCategoria=categoria)
        if busqueda:
            queryset = queryset.filter(NombreProducto__icontains=busqueda)

        return queryset
    @action(detail=True, methods=["get", "patch", "delete"])
    def imagen(self, request, pk=None):
        producto = self.get_object()

        if request.method == "GET":
            if not producto.Foto:
                return Response({"FotoBase64": None})

            return Response({
                "Id": producto.Id,
                "FotoBase64": base64.b64encode(bytes(producto.Foto)).decode("utf-8"),
            })

        if request.method == "DELETE":
            producto.Foto = None
            producto.save(update_fields=["Foto"])
            return Response({"detail": "Imagen eliminada correctamente."})

        foto = request.data.get("Foto") or request.data.get("FotoBase64")

        if not foto:
            raise serializers.ValidationError({"Foto": "Envia la imagen en base64."})

        if "," in foto:
            foto = foto.split(",", 1)[1]

        try:
            producto.Foto = base64.b64decode(foto)
        except Exception as exc:
            raise serializers.ValidationError({"Foto": "La imagen debe enviarse en formato base64 valido."}) from exc

        producto.save(update_fields=["Foto"])
        return Response(ProductoSerializer(producto).data)


class PedidoViewSet(ModelViewSet):
    queryset = Pedido.objects.select_related("IdCliente", "IdMetodoPago", "IdMetodoEnvio", "IdEstado").all().order_by("-Id")
    serializer_class = PedidoSerializer

    def perform_create(self, serializer):
        serializer.save(FechaPedido=timezone.now(), Total=0)

    @action(detail=False, methods=["post"])
    def crear_con_procedimiento(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        with connection.cursor() as cursor:
            cursor.execute(
                """
                DECLARE @IdPedido INT;
                EXEC sp_CrearPedido
                    @IdCliente = %s,
                    @IdMetodoPago = %s,
                    @IdMetodoEnvio = %s,
                    @IdEstado = %s,
                    @IdPedido = @IdPedido OUTPUT;
                SELECT @IdPedido;
                """,
                [
                    data["IdCliente"].Id,
                    data["IdMetodoPago"].Id,
                    data["IdMetodoEnvio"].Id,
                    data["IdEstado"].Id,
                ],
            )
            id_pedido = cursor.fetchone()[0]

        pedido = Pedido.objects.get(pk=id_pedido)
        return Response(PedidoSerializer(pedido).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=["post"])
    def agregar_producto(self, request, pk=None):
        serializer = AgregarProductoPedidoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        with connection.cursor() as cursor:
            cursor.execute(
                "EXEC sp_AgregarProductoAPedido @IdPedido = %s, @IdProducto = %s, @Cantidad = %s",
                [pk, serializer.validated_data["IdProducto"], serializer.validated_data["Cantidad"]],
            )

        pedido = Pedido.objects.get(pk=pk)
        return Response(PedidoSerializer(pedido).data)


class DetallePedidoViewSet(ModelViewSet):
    queryset = DetallePedido.objects.select_related("IdPedido", "IdProducto").all().order_by("Id")
    serializer_class = DetallePedidoSerializer

    def create(self, request, *args, **kwargs):
        raise serializers.ValidationError(
            "Usa POST /api/pedidos/{id}/agregar_producto/ para respetar stock, precio y total."
        )


class CarritoViewSet(ModelViewSet):
    queryset = Carrito.objects.select_related("IdProducto", "IdCliente", "IdVendedor").all().order_by("-FechaAgregado")
    serializer_class = CarritoSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        cliente = self.request.query_params.get("cliente")

        if cliente:
            queryset = queryset.filter(IdCliente=cliente)

        return queryset

    @action(detail=False, methods=["delete"])
    def limpiar(self, request):
        cliente = request.query_params.get("cliente")

        if not cliente:
            raise serializers.ValidationError("El parametro cliente es requerido.")

        deleted_count, _ = self.get_queryset().filter(IdCliente=cliente).delete()
        return Response({"eliminados": deleted_count})


class VentaViewSet(ModelViewSet):
    queryset = Venta.objects.select_related("IdPedido", "IdVendedor", "IdEstado").all().order_by("-Id")
    serializer_class = VentaSerializer

    def perform_create(self, serializer):
        serializer.save(FechaVenta=timezone.now(), TotalVenta=serializer.validated_data.get("TotalVenta", 0))


class HistorialBusquedaViewSet(ModelViewSet):
    queryset = HistorialBusqueda.objects.select_related("IdCliente").all().order_by("-FechaBusqueda")
    serializer_class = HistorialBusquedaSerializer

    def perform_create(self, serializer):
        serializer.save(FechaBusqueda=timezone.now())


class ResenaViewSet(ModelViewSet):
    queryset = Resena.objects.select_related("IdCliente", "IdProducto").all().order_by("-Fecha")
    serializer_class = ResenaSerializer

    def perform_create(self, serializer):
        serializer.save(Fecha=timezone.now())


class CredencialClienteViewSet(ModelViewSet):
    queryset = CredencialCliente.objects.select_related("IdCliente").all().order_by("Id")
    serializer_class = CredencialClienteSerializer


class CredencialVendedorViewSet(ModelViewSet):
    queryset = CredencialVendedor.objects.select_related("IdVendedor").all().order_by("Id")
    serializer_class = CredencialVendedorSerializer


class ReporteDetallePedidoViewSet(ReadOnlyModelViewSet):
    queryset = VwDetallePedidos.objects.all().order_by("-FechaPedido")
    serializer_class = VwDetallePedidosSerializer


class ReporteVentasPorVendedorViewSet(ReadOnlyModelViewSet):
    queryset = VwVentasPorVendedor.objects.all().order_by("-TotalVendido")
    serializer_class = VwVentasPorVendedorSerializer
