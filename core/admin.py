from django.contrib import admin
from .models import Producto, Restaurante, Cliente, Venta, DetalleVenta

class DetalleInline(admin.TabularInline):
    model = DetalleVenta
    extra = 0

@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    inlines = [DetalleInline]
    list_display = ('id', 'estado', 'cliente', 'creado')  # ← corregido: antes decía 'fecha'

admin.site.register(Producto)
admin.site.register(Restaurante)
admin.site.register(Cliente)