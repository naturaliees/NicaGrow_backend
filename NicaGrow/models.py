from django.db import models
from django.core.validators import MaxValueValidator, MinValueValidator


class Ciudad(models.Model):
    Id = models.CharField(max_length=3, primary_key=True, db_column="Id")
    Ciudad = models.CharField(max_length=50, unique=True, db_column="Ciudad")

    class Meta:
        managed = False
        db_table = "Ciudades"

    def __str__(self):
        return self.Ciudad


class Categoria(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    Categoria = models.CharField(max_length=50, unique=True, db_column="Categoria")

    class Meta:
        managed = False
        db_table = "Categorias"

    def __str__(self):
        return self.Categoria


class Estado(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    TipoEstado = models.CharField(max_length=50, unique=True, db_column="TipoEstado")

    class Meta:
        managed = False
        db_table = "Estados"

    def __str__(self):
        return self.TipoEstado


class MetodoPago(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    Metodo = models.CharField(max_length=50, unique=True, db_column="Metodo")

    class Meta:
        managed = False
        db_table = "MetodoPago"

    def __str__(self):
        return self.Metodo


class MetodoEnvio(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    MetodoEnvio = models.CharField(max_length=50, unique=True, db_column="MetodoEnvio")

    class Meta:
        managed = False
        db_table = "MetodosEnvio"

    def __str__(self):
        return self.MetodoEnvio


class Cliente(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    Nombre = models.CharField(max_length=50, db_column="Nombre")
    Apellidos = models.CharField(max_length=50, db_column="Apellidos")
    Correo = models.EmailField(max_length=80, unique=True, db_column="Correo")
    Telefono = models.CharField(max_length=20, unique=True, db_column="Telefono")
    FNacimiento = models.DateField(db_column="FNacimiento")
    IdCiudad = models.ForeignKey(Ciudad, on_delete=models.DO_NOTHING, db_column="IdCiudad")

    class Meta:
        managed = False
        db_table = "Clientes"

    def __str__(self):
        return f"{self.Nombre} {self.Apellidos}"


class Vendedor(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    Nombre = models.CharField(max_length=50, db_column="Nombre")
    Apellidos = models.CharField(max_length=50, db_column="Apellidos")
    NombreNegocio = models.CharField(max_length=80, db_column="NombreNegocio")
    Correo = models.EmailField(max_length=80, unique=True, db_column="Correo")
    Telefono = models.CharField(max_length=20, unique=True, db_column="Telefono")
    FNacimiento = models.DateField(db_column="FNacimiento")
    IdCiudad = models.ForeignKey(Ciudad, on_delete=models.DO_NOTHING, db_column="IdCiudad")

    class Meta:
        managed = False
        db_table = "Vendedores"

    def __str__(self):
        return self.NombreNegocio


class Producto(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdVendedor = models.ForeignKey(Vendedor, on_delete=models.DO_NOTHING, db_column="IdVendedor")
    NombreProducto = models.CharField(max_length=80, db_column="NombreProducto")
    Foto = models.BinaryField(null=True, blank=True, db_column="Foto")
    Precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)], db_column="Precio")
    Stock = models.IntegerField(validators=[MinValueValidator(0)], db_column="Stock")
    IdCategoria = models.ForeignKey(Categoria, on_delete=models.DO_NOTHING, db_column="IdCategoria")

    class Meta:
        managed = False
        db_table = "Productos"

    def __str__(self):
        return self.NombreProducto


class Pedido(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdCliente = models.ForeignKey(Cliente, on_delete=models.DO_NOTHING, db_column="IdCliente")
    FechaPedido = models.DateTimeField(db_column="FechaPedido")
    Total = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], db_column="Total")
    IdMetodoPago = models.ForeignKey(MetodoPago, on_delete=models.DO_NOTHING, db_column="IdMetodoPago")
    IdMetodoEnvio = models.ForeignKey(MetodoEnvio, on_delete=models.DO_NOTHING, db_column="IdMetodoEnvio")
    IdEstado = models.ForeignKey(Estado, on_delete=models.DO_NOTHING, db_column="IdEstado")

    class Meta:
        managed = False
        db_table = "Pedidos"

    def __str__(self):
        return f"Pedido {self.Id}"


class DetallePedido(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdPedido = models.ForeignKey(Pedido, on_delete=models.DO_NOTHING, db_column="IdPedido")
    IdProducto = models.ForeignKey(Producto, on_delete=models.DO_NOTHING, db_column="IdProducto")
    Cantidad = models.IntegerField(validators=[MinValueValidator(1)], db_column="Cantidad")
    PrecioUnitario = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)], db_column="PrecioUnitario")
    Subtotal = models.DecimalField(max_digits=21, decimal_places=2, db_column="Subtotal", editable=False)

    class Meta:
        managed = False
        db_table = "DetallePedido"

    def __str__(self):
        return f"Detalle {self.Id}"


class Carrito(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdProducto = models.ForeignKey(Producto, on_delete=models.DO_NOTHING, db_column="IdProducto")
    IdCliente = models.ForeignKey(Cliente, on_delete=models.DO_NOTHING, db_column="IdCliente")
    IdVendedor = models.ForeignKey(Vendedor, on_delete=models.DO_NOTHING, db_column="IdVendedor")
    Cantidad = models.IntegerField(validators=[MinValueValidator(1)], db_column="Cantidad")
    Precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)], db_column="Precio")
    Subtotal = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], db_column="Subtotal")
    FechaAgregado = models.DateTimeField(db_column="FechaAgregado")

    class Meta:
        managed = False
        db_table = "Carrito"

    def __str__(self):
        return f"Carrito {self.Id}"


class Venta(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdPedido = models.ForeignKey(Pedido, on_delete=models.DO_NOTHING, db_column="IdPedido")
    IdVendedor = models.ForeignKey(Vendedor, on_delete=models.DO_NOTHING, db_column="IdVendedor")
    FechaVenta = models.DateTimeField(db_column="FechaVenta")
    TotalVenta = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0)], db_column="TotalVenta")
    IdEstado = models.ForeignKey(Estado, on_delete=models.DO_NOTHING, db_column="IdEstado")

    class Meta:
        managed = False
        db_table = "Ventas"

    def __str__(self):
        return f"Venta {self.Id}"


class HistorialBusqueda(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdCliente = models.ForeignKey(Cliente, on_delete=models.DO_NOTHING, db_column="IdCliente")
    Busqueda = models.CharField(max_length=255, db_column="Busqueda")
    FechaBusqueda = models.DateTimeField(db_column="FechaBusqueda")

    class Meta:
        managed = False
        db_table = "HistorialBusqueda"

    def __str__(self):
        return self.Busqueda


class Resena(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdCliente = models.ForeignKey(Cliente, on_delete=models.DO_NOTHING, db_column="IdCliente")
    IdProducto = models.ForeignKey(Producto, on_delete=models.DO_NOTHING, db_column="IdProducto")
    Calificacion = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)], db_column="Calificacion")
    Descripcion = models.CharField(max_length=255, null=True, blank=True, db_column="Descripcion")
    Fecha = models.DateTimeField(db_column="Fecha")

    class Meta:
        managed = False
        db_table = "Resenas"

    def __str__(self):
        return f"Resena {self.Id}"


class CredencialCliente(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdCliente = models.OneToOneField(Cliente, on_delete=models.DO_NOTHING, db_column="IdCliente")
    Contrasena = models.CharField(max_length=255, db_column="Contrasena")
    CodigoVerificacion = models.CharField(max_length=6, null=True, blank=True, db_column="CodigoVerificacion")
    CorreoCliente = models.EmailField(max_length=80, db_column="CorreoCliente")

    class Meta:
        managed = False
        db_table = "CredencialesCliente"


class CredencialVendedor(models.Model):
    Id = models.AutoField(primary_key=True, db_column="Id")
    IdVendedor = models.OneToOneField(Vendedor, on_delete=models.DO_NOTHING, db_column="IdVendedor")
    Contrasena = models.CharField(max_length=255, db_column="Contrasena")
    CodigoVerificacion = models.CharField(max_length=6, null=True, blank=True, db_column="CodigoVerificacion")
    CorreoVendedor = models.EmailField(max_length=80, db_column="CorreoVendedor")

    class Meta:
        managed = False
        db_table = "CredencialesVendedor"


class VwDetallePedidos(models.Model):
    IdPedido = models.IntegerField(primary_key=True, db_column="IdPedido")
    FechaPedido = models.DateTimeField(db_column="FechaPedido")
    Cliente = models.CharField(max_length=101, db_column="Cliente")
    NombreProducto = models.CharField(max_length=80, db_column="NombreProducto")
    Vendedor = models.CharField(max_length=80, db_column="Vendedor")
    Cantidad = models.IntegerField(db_column="Cantidad")
    PrecioUnitario = models.DecimalField(max_digits=10, decimal_places=2, db_column="PrecioUnitario")
    Subtotal = models.DecimalField(max_digits=21, decimal_places=2, db_column="Subtotal")
    Total = models.DecimalField(max_digits=10, decimal_places=2, db_column="Total")
    MetodoPago = models.CharField(max_length=50, db_column="MetodoPago")
    MetodoEnvio = models.CharField(max_length=50, db_column="MetodoEnvio")
    Estado = models.CharField(max_length=50, db_column="Estado")

    class Meta:
        managed = False
        db_table = "vw_DetallePedidos"


class VwVentasPorVendedor(models.Model):
    IdVendedor = models.IntegerField(primary_key=True, db_column="IdVendedor")
    NombreNegocio = models.CharField(max_length=80, db_column="NombreNegocio")
    CantidadPedidos = models.IntegerField(db_column="CantidadPedidos")
    ProductosVendidos = models.IntegerField(db_column="ProductosVendidos")
    TotalVendido = models.DecimalField(max_digits=38, decimal_places=2, db_column="TotalVendido")

    class Meta:
        managed = False
        db_table = "vw_VentasPorVendedor"
