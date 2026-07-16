from django.urls import path
from . import views

urlpatterns = [
    path('add/', views.add_material, name='add_material'),
    path('supplier/', views.supplier_materials, name='supplier_materials'),
    path('customer/', views.customer_materials, name='customer_materials'),
    path('adm/materials/', views.admin_materials, name='admin_materials'),
    # CATEGORY ADMIN
    path('categories/', views.category_list, name='category_list'),
    path('categories/add/', views.add_category, name='add_category'),
    path('categories/edit/<int:id>/', views.edit_category, name='edit_category'),
    path('categories/delete/<int:id>/', views.delete_category, name='delete_category'),


    path('cart/add/<int:id>/', views.add_to_cart, name='add_to_cart'),
path('cart/', views.view_cart, name='view_cart'),
path('order/place/', views.place_order, name='place_order'),
path('supplier/orders/', views.supplier_orders, name='supplier_orders'),
path('order/accept/<int:id>/', views.accept_order, name='accept_order'),
path('order/reject/<int:id>/', views.reject_order, name='reject_order'),
path('my-orders/', views.my_orders, name='my_orders'),

    path('cart/increase/<int:id>/', views.increase_qty, name='increase_qty'),
path('cart/decrease/<int:id>/', views.decrease_qty, name='decrease_qty'),
path('cart/remove/<int:id>/', views.remove_item, name='remove_item'),
path('order/cod-paid/<int:id>/',views.cod_paid,name='cod_paid'),

path('chatbot/', views.chatbot_response, name='chatbot'),

path('suppliers/', views.all_suppliers, name='all_suppliers'),

path(
    'rate-supplier/<int:id>/',
    views.rate_supplier,
    name='rate_supplier'
),

path(
    'material-review/<int:id>/',
    views.add_material_review,
    name='add_material_review'
),
path(
    'material/<int:id>/',
    views.material_detail,
    name='material_detail'
),
path(
'delivery-complete/<int:id>/',
views.complete_delivery,
name='delivery_complete'
),


    path(
        'edit-material/<int:id>/',
        views.edit_material,
        name='edit_material'
    ),
path(
    'delete-material/<int:id>/',
    views.delete_material,
    name='delete_material'
),
path(
    'invoice/<int:id>/',
    views.download_invoice,
    name='download_invoice'
),
path(
    'supplier-revenue/',
    views.supplier_revenue,
    name='supplier_revenue'
),
path(
    'notify/<int:id>/',
    views.notify_me,
    name='notify_me'
),
path(
    'notifications/',
    views.notifications,
    name='notifications'
),
]