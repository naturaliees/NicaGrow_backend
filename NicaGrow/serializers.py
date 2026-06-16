import base64

from django.contrib.auth.hashers import make_password
from django.utils import timezone
from rest_framework import serializers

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


class CiudadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ciudad
        fields = ["Id", "Ciudad"]


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["Id", "Categoria"]
        read_only_fields = ["Id"]


class EstadoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Estado
        fields = ["Id", "TipoEstado"]
        read_only_fields = ["Id"]


class MetodoPagoSerializer(serializers.ModelSerializer):
    class Meta:
        model = MetodoPago
        fields = ["Id", "Metodo"]
        read_only_fields = ["Id"]


class MetodoEnvioSerializer(serializers.ModelSerializer):
    class Meta:
        model = MetodoEnvio
        fields = ["Id", "MetodoEnvio"]
        read_only_fields = ["Id"]


class ClienteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cliente
        fields = ["Id", "Nombre", "Apellidos", "Correo", "Telefono", "FNacimiento", "IdCiudad"]
        read_only_fields = ["Id"]


class VendedorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vendedor
        fields = ["Id", "Nombre", "Apellidos", "NombreNegocio", "Correo", "Telefono", "FNacimiento", "IdCiudad"]
        read_only_fields = ["Id"]


class ProductoSerializer(serializers.ModelSerializer):
    FotoBase64 = serializers.SerializerMethodField(read_only=True)
    Foto = serializers.CharField(write_only=True, required=False, allow_blank=True, allow_null=True)

    class Meta:
        model = Producto
        fields = ["Id", "IdVendedor", "NombreProducto", "Foto", "FotoBase64", "Precio", "Stock", "IdCategoria"]
        read_only_fields = ["Id", "FotoBase64"]

    def get_FotoBase64(self, obj):
        if not obj.Foto:
            return None
        return base64.b64encode(bytes(obj.Foto)).decode("utf-8")

    def validate_Foto(self, value):
        if not value:
         return None

        if "," in value:
            value = value.split(",", 1)[1]

        try:
            return base64.b64decode(value)
        except Exception as exc:
            raise serializers.ValidationError("La imagen debe enviarse en formato base64 valido.") from exc


class PedidoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pedido
        fields = ["Id", "IdCliente", "FechaPedido", "Total", "IdMetodoPago", "IdMetodoEnvio", "IdEstado"]
        read_only_fields = ["Id", "FechaPedido", "Total"]


class DetallePedidoSerializer(serializers.ModelSerializer):
    class Meta:
        model = DetallePedido
        fields = ["Id", "IdPedido", "IdProducto", "Cantidad", "PrecioUnitario", "Subtotal"]
        read_only_fields = ["Id", "PrecioUnitario", "Subtotal"]


class CarritoSerializer(serializers.ModelSerializer):
    NombreProducto = serializers.CharField(source="IdProducto.NombreProducto", read_only=True)
    FotoBase64 = serializers.SerializerMethodField(read_only=True)
    Subtotal = serializers.SerializerMethodField(read_only=True)

    class Meta:
        model = Carrito
        fields = [
            "Id",
            "IdProducto",
            "IdCliente",
            "IdVendedor",
            "Cantidad",
            "Precio",
            "Subtotal",
            "FechaAgregado",
            "NombreProducto",
            "FotoBase64",
        ]
        read_only_fields = ["Id", "IdVendedor", "Precio", "Subtotal", "FechaAgregado", "NombreProducto", "FotoBase64"]

    def get_FotoBase64(self, obj):
        if not obj.IdProducto.Foto:
            return None
        return base64.b64encode(bytes(obj.IdProducto.Foto)).decode("utf-8")

    def get_Subtotal(self, obj):
        return obj.Precio * obj.Cantidad

    def create(self, validated_data):
        producto = validated_data["IdProducto"]
        validated_data["IdVendedor"] = producto.IdVendedor
        validated_data["Precio"] = producto.Precio
        validated_data["FechaAgregado"] = timezone.now()
        return super().create(validated_data)

    def update(self, instance, validated_data):
        producto = validated_data.get("IdProducto", instance.IdProducto)
        validated_data["IdVendedor"] = producto.IdVendedor
        validated_data["Precio"] = producto.Precio
        return super().update(instance, validated_data)


class VentaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Venta
        fields = ["Id", "IdPedido", "IdVendedor", "FechaVenta", "TotalVenta", "IdEstado"]
        read_only_fields = ["Id", "FechaVenta", "TotalVenta"]


class HistorialBusquedaSerializer(serializers.ModelSerializer):
    class Meta:
        model = HistorialBusqueda
        fields = ["Id", "IdCliente", "Busqueda", "FechaBusqueda"]
        read_only_fields = ["Id", "FechaBusqueda"]


class ResenaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Resena
        fields = ["Id", "IdCliente", "IdProducto", "Calificacion", "Descripcion", "Fecha"]
        read_only_fields = ["Id", "Fecha"]


class CredencialClienteSerializer(serializers.ModelSerializer):
    Contrasena = serializers.CharField(write_only=True)

    class Meta:
        model = CredencialCliente
        fields = ["Id", "IdCliente", "Contrasena", "CodigoVerificacion", "CorreoCliente"]
        read_only_fields = ["Id"]

    def create(self, validated_data):
        validated_data["Contrasena"] = make_password(validated_data["Contrasena"])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if "Contrasena" in validated_data:
            validated_data["Contrasena"] = make_password(validated_data["Contrasena"])
        return super().update(instance, validated_data)


class CredencialVendedorSerializer(serializers.ModelSerializer):
    Contrasena = serializers.CharField(write_only=True)

    class Meta:
        model = CredencialVendedor
        fields = ["Id", "IdVendedor", "Contrasena", "CodigoVerificacion", "CorreoVendedor"]
        read_only_fields = ["Id"]

    def create(self, validated_data):
        validated_data["Contrasena"] = make_password(validated_data["Contrasena"])
        return super().create(validated_data)

    def update(self, instance, validated_data):
        if "Contrasena" in validated_data:
            validated_data["Contrasena"] = make_password(validated_data["Contrasena"])
        return super().update(instance, validated_data)


class RegistroClienteSerializer(serializers.Serializer):
    Nombre = serializers.CharField(max_length=50)
    Apellidos = serializers.CharField(max_length=50)
    Correo = serializers.EmailField(max_length=80)
    Telefono = serializers.CharField(max_length=20)
    FNacimiento = serializers.DateField()
    IdCiudad = serializers.PrimaryKeyRelatedField(queryset=Ciudad.objects.all())
    Contrasena = serializers.CharField(write_only=True, min_length=6)


class RegistroVendedorSerializer(serializers.Serializer):
    Nombre = serializers.CharField(max_length=50)
    Apellidos = serializers.CharField(max_length=50)
    NombreNegocio = serializers.CharField(max_length=80)
    Correo = serializers.EmailField(max_length=80)
    Telefono = serializers.CharField(max_length=20)
    FNacimiento = serializers.DateField()
    IdCiudad = serializers.PrimaryKeyRelatedField(queryset=Ciudad.objects.all())
    Contrasena = serializers.CharField(write_only=True, min_length=6)


class LoginSerializer(serializers.Serializer):
    Correo = serializers.EmailField()
    Contrasena = serializers.CharField(write_only=True)


class AgregarProductoPedidoSerializer(serializers.Serializer):
    IdProducto = serializers.IntegerField()
    Cantidad = serializers.IntegerField(min_value=1)


class VwDetallePedidosSerializer(serializers.ModelSerializer):
    class Meta:
        model = VwDetallePedidos
        fields = "__all__"


class VwVentasPorVendedorSerializer(serializers.ModelSerializer):
    class Meta:
        model = VwVentasPorVendedor
        fields = "__all__"
