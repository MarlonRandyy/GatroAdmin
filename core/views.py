from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
from django.db.models import Sum, ExpressionWrapper, F, DecimalField
from django.utils import timezone

from .models import Producto, Restaurante, Venta, DetalleVenta, Cliente
from .forms import ProductoForm, RestauranteForm, ClienteForm, VentaMetodoPagoForm

@login_required
def home(request):
    return render(request, 'core/home.html')

# ------------------ Productos ------------------

@login_required
def productos_list(request):
    productos = Producto.objects.filter(activo=True).order_by('-creado')
    form = ProductoForm()
    if request.method == 'POST':
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, 'Producto creado.')
            return redirect('productos_list')
    return render(request, 'core/productos_list.html', {'productos': productos, 'form': form})

@login_required
def producto_create(request):
    form = ProductoForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Producto creado.')
        return redirect('productos_list')
    return render(request, 'core/producto_form.html', {'form': form})

@login_required
def producto_edit(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    form = ProductoForm(request.POST or None, request.FILES or None, instance=producto)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Producto actualizado.')
        return redirect('productos_list')
    return render(request, 'core/producto_form.html', {'form': form, 'producto': producto})

@login_required
def producto_desactivar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        if producto.activo:
            producto.activo = False
            producto.save()
            messages.success(request, f"Producto '{producto.nombre}' desactivado correctamente.")
        else:
            messages.warning(request, f"Producto '{producto.nombre}' ya estaba desactivado.")
        return redirect('productos_list')
    return render(request, 'core/confirm_delete.html', {'obj': producto})

@login_required
def productos_archivados(request):
    productos = Producto.objects.filter(activo=False).order_by('-creado')
    return render(request, 'core/productos_archivados.html', {'productos': productos})

@login_required
def producto_reactivar(request, pk):
    producto = get_object_or_404(Producto, pk=pk)
    if request.method == 'POST':
        if not producto.activo:
            producto.activo = True
            producto.save()
            messages.success(request, f"Producto '{producto.nombre}' reactivado correctamente.")
        else:
            messages.info(request, f"Producto '{producto.nombre}' ya estaba activo.")
        return redirect('productos_archivados')
    return render(request, 'core/confirm_restore.html', {'obj': producto})

# ------------------ Usuario / Restaurante ------------------

@login_required
def usuario_restaurante(request):
    instance = getattr(request.user, 'restaurante', None)
    form = RestauranteForm(request.POST or None, request.FILES or None, instance=instance)
    if request.method == 'POST' and form.is_valid():
        restaurante = form.save(commit=False)
        restaurante.propietario = request.user
        restaurante.save()
        messages.success(request, 'Datos del restaurante guardados.')
        return redirect('usuario_restaurante')
    return render(request, 'core/usuario.html', {'form': form, 'restaurante': instance})

# ------------------ Ventas / Carrito ------------------

def _venta_borrador(request):
    """Obtiene o crea una venta en borrador para el usuario."""
    venta = Venta.objects.filter(creado_por=request.user, estado='draft').first()
    if not venta:
        restaurante = getattr(request.user, 'restaurante', None)
        venta = Venta.objects.create(creado_por=request.user, restaurante=restaurante)
    return venta

@login_required
def ventas(request):
    productos = Producto.objects.filter(activo=True).order_by('-creado')
    venta = _venta_borrador(request)
    cliente_form = ClienteForm(instance=venta.cliente)
    pago_form = VentaMetodoPagoForm(instance=venta)
    return render(request, 'core/ventas.html', {
        'productos': productos,
        'venta': venta,
        'cliente_form': cliente_form,
        'pago_form': pago_form
    })

@login_required
def venta_cliente_update(request):
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método inválido'}, status=400)

    venta = _venta_borrador(request)

    cliente_id = request.POST.get('cliente_id')
    if cliente_id:
        cliente = get_object_or_404(Cliente, id=cliente_id)
    else:
        cliente = venta.cliente or Cliente()

    cliente_form = ClienteForm(request.POST, instance=cliente)
    pago_form = VentaMetodoPagoForm(request.POST, instance=venta)

    if cliente_form.is_valid() and pago_form.is_valid():
        cliente = cliente_form.save()
        venta.cliente = cliente
        venta = pago_form.save()
        return JsonResponse({'ok': True, 'venta_total': float(venta.total())})

    return JsonResponse({
        'ok': False,
        'errors': {'cliente': cliente_form.errors, 'venta': pago_form.errors}
    }, status=400)

@login_required
def cart_add(request):
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método inválido'}, status=400)
    producto_id = request.POST.get('producto_id')
    cantidad = int(request.POST.get('cantidad', 1))
    producto = get_object_or_404(Producto, id=producto_id, activo=True)
    venta = _venta_borrador(request)
    detalle = venta.detalles.filter(producto=producto).first()
    if detalle:
        detalle.cantidad += cantidad
        detalle.save()
    else:
        DetalleVenta.objects.create(
            venta=venta, producto=producto, cantidad=cantidad, precio_unitario=producto.precio
        )
    return JsonResponse({'ok': True, 'venta_total': float(venta.total())})

@login_required
def cart_update(request, detalle_id):
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método inválido'}, status=400)
    detalle = get_object_or_404(DetalleVenta, id=detalle_id, venta__creado_por=request.user, venta__estado='draft')
    cantidad = int(request.POST.get('cantidad', 1))
    if cantidad <= 0:
        venta = detalle.venta
        detalle.delete()
        return JsonResponse({'ok': True, 'subtotal': 0.0, 'venta_total': float(venta.total())})
    else:
        detalle.cantidad = cantidad
        detalle.save()
        return JsonResponse({'ok': True, 'subtotal': float(detalle.subtotal()), 'venta_total': float(detalle.venta.total())})

@login_required
def cart_remove(request, detalle_id):
    if request.method != 'POST':
        return JsonResponse({'ok': False, 'error': 'Método inválido'}, status=400)
    detalle = get_object_or_404(DetalleVenta, id=detalle_id, venta__creado_por=request.user, venta__estado='draft')
    venta = detalle.venta
    detalle.delete()
    return JsonResponse({'ok': True, 'venta_total': float(venta.total())})

@login_required
def venta_confirmar(request):
    venta = _venta_borrador(request)
    if venta.detalles.count() == 0:
        messages.error(request, 'No hay productos en la venta.')
        return redirect('ventas')
    venta.estado = 'confirmed'
    venta.save()
    messages.success(request, 'Venta confirmada.')
    return redirect('factura', venta_id=venta.id)

@login_required
def factura(request, venta_id):
    venta = get_object_or_404(Venta, id=venta_id, creado_por=request.user)
    return render(request, 'core/factura.html', {'venta': venta})

# ------------------ Cierres (diario / mensual) ------------------

@login_required
def reportes(request):
    hoy = timezone.localdate()
    inicio_mes = hoy.replace(day=1)

    # Ventas confirmadas
    ventas_hoy = Venta.objects.filter(estado='confirmed', creado__date=hoy)
    ventas_mes = Venta.objects.filter(
        estado='confirmed',
        creado__date__gte=inicio_mes,
        creado__date__lte=hoy
    )

    total_hoy = sum(v.total() for v in ventas_hoy)
    total_mes = sum(v.total() for v in ventas_mes)

    # 🔹 Totales por método de pago
    detalles_hoy = (
        DetalleVenta.objects
        .filter(venta__estado='confirmed', venta__creado__date=hoy)
        .annotate(
            subtotal=ExpressionWrapper(
                F('precio_unitario') * F('cantidad'),
                output_field=DecimalField(max_digits=12, decimal_places=2)
            )
        )
        .values('venta__metodo_pago')
        .annotate(monto=Sum('subtotal'))
    )

    detalles_mes = (
        DetalleVenta.objects
        .filter(
            venta__estado='confirmed',
            venta__creado__date__gte=inicio_mes,
            venta__creado__date__lte=hoy
        )
        .annotate(
            subtotal=ExpressionWrapper(
                F('precio_unitario') * F('cantidad'),
                output_field=DecimalField(max_digits=12, decimal_places=2)
            )
        )
        .values('venta__metodo_pago')
        .annotate(monto=Sum('subtotal'))
    )

    # Top productos
    top_productos = (
        DetalleVenta.objects
        .filter(
            venta__estado='confirmed',
            venta__creado__date__gte=inicio_mes,
            venta__creado__date__lte=hoy
        )
        .annotate(
            ingresos=ExpressionWrapper(
                F('precio_unitario') * F('cantidad'),
                output_field=DecimalField(max_digits=12, decimal_places=2)
            )
        )
        .values('producto__nombre')
        .annotate(
            cantidad=Sum('cantidad'),
            ingresos=Sum('ingresos')
        )
        .order_by('-cantidad')[:10]
    )

    ctx = {
        'hoy': hoy,
        'inicio_mes': inicio_mes,
        'total_hoy': total_hoy,
        'total_mes': total_mes,
        'ventas_hoy_count': ventas_hoy.count(),
        'ventas_mes_count': ventas_mes.count(),
        'por_metodo_hoy': list(detalles_hoy),
        'por_metodo_mes': list(detalles_mes),
        'top_productos': list(top_productos),
        'ventas_hoy': ventas_hoy
    }
    return render(request, 'core/reportes.html', ctx)