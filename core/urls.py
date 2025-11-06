from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),

    # Productos
    path('productos/', views.productos_list, name='productos_list'),
    path('productos/nuevo/', views.producto_create, name='producto_create'),
    path('productos/<int:pk>/editar/', views.producto_edit, name='producto_edit'),
    path('productos/<int:pk>/desactivar/', views.producto_desactivar, name='producto_desactivar'),
    path('productos/archivados/', views.productos_archivados, name='productos_archivados'),
    path('productos/<int:pk>/reactivar/', views.producto_reactivar, name='producto_reactivar'),
   
    # Usuario
    path('usuario/', views.usuario_restaurante, name='usuario_restaurante'),

    # Ventas y carrito (con AJAX)
    path('ventas/', views.ventas, name='ventas'),
    path('ventas/add/', views.cart_add, name='cart_add'),
    path('ventas/update/<int:detalle_id>/', views.cart_update, name='cart_update'),
    path('ventas/remove/<int:detalle_id>/', views.cart_remove, name='cart_remove'),

    # Guardar cliente + método de pago sin recargar (AJAX)
    path('ventas/cliente/', views.venta_cliente_update, name='venta_cliente_update'),

    # Confirmar venta e imprimir factura
    path('ventas/confirmar/', views.venta_confirmar, name='venta_confirmar'),
    path('factura/<int:venta_id>/', views.factura, name='factura'),

    # Cierres (diario y mensual)
    path('reportes/', views.reportes, name='reportes'),
]