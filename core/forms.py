from django import forms
from .models import Producto, Restaurante, Cliente, Venta

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['nombre','descripcion','imagen','precio','activo']

class RestauranteForm(forms.ModelForm):
    class Meta:
        model = Restaurante
        fields = ['nombre','ubicacion','telefono','rif_o_nit','logo','nota_factura']

class ClienteForm(forms.ModelForm):
    #  cédula
    class Meta:
        model = Cliente
        fields = ['nombre','cedula','telefono','email','direccion']

class VentaMetodoPagoForm(forms.ModelForm):
    # Permite cambiar método de pago y observación en el borrador
    class Meta:
        model = Venta
        fields = ['metodo_pago','observacion']
