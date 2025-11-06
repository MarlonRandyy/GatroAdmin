from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Restaurante(models.Model):
    propietario = models.OneToOneField(User, on_delete=models.CASCADE, related_name='restaurante')
    nombre = models.CharField(max_length=120)
    ubicacion = models.CharField(max_length=200, blank=True)
    telefono = models.CharField(max_length=50, blank=True)
    rif_o_nit = models.CharField(max_length=50, blank=True)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    nota_factura = models.CharField(max_length=200, blank=True, help_text='Texto breve al pie de factura')

    def __str__(self):
        return self.nombre

class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=6, decimal_places=2)
    imagen = models.ImageField(upload_to='productos/', blank=True, null=True)
    activo = models.BooleanField(default=True)
    creado = models.DateTimeField(default=timezone.now)  # ← Campo agregado

    def __str__(self):
        return self.nombre

class Cliente(models.Model):
    nombre = models.CharField(max_length=100)
    cedula = models.CharField(max_length=15, unique=True, null=True, blank=True)
    direccion = models.CharField(max_length=200, blank=True, null=True)
    telefono = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(max_length=100, blank=True, null=True)

    def __str__(self):
        return f"{self.nombre} - {self.cedula if self.cedula else ''}"

class Venta(models.Model):
    METODOS = (
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
    )
    ESTADOS = (('draft', 'Borrador'), ('confirmed', 'Confirmada'))

    restaurante = models.ForeignKey(Restaurante, on_delete=models.CASCADE, null=True, blank=True)
    cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True, blank=True)
    estado = models.CharField(max_length=10, choices=ESTADOS, default='draft')
    metodo_pago = models.CharField(max_length=15, choices=METODOS, default='efectivo')
    creado_por = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    creado = models.DateTimeField(default=timezone.now)  # ← Renombrado desde "fecha"
    observacion = models.CharField(max_length=240, blank=True)

    def total(self):
        return sum([d.subtotal() for d in self.detalles.all()])

    def __str__(self):
        return f"Venta #{self.id} - {self.get_estado_display()}"

class DetalleVenta(models.Model):
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT)
    cantidad = models.PositiveIntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

    def subtotal(self):
        return self.precio_unitario * self.cantidad

    def __str__(self):
        return f"{self.producto} x {self.cantidad}"