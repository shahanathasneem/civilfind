from django.shortcuts import render, redirect,  get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Material
from django.contrib import messages
from .models import Material, Category


@login_required
def add_material(request):
    if request.user.user_type != 'supplier':
        return redirect('login')

    categories = Category.objects.all()

    if request.method == 'POST':
        name = request.POST.get('name')
        price = request.POST.get('price')
        quantity = request.POST.get('quantity')
        description = request.POST.get('description')
        category_id = request.POST.get('category')
        image = request.FILES.get('image')

        category = Category.objects.get(id=category_id)

        Material.objects.create(
            supplier=request.user,
            category=category,
            name=name,
            price=price,
            quantity=quantity,
            description=description,
            image=image
        )

        return redirect('supplier_materials')

    return render(request, 'add_material.html', {'categories': categories})

# SUPPLIER VIEW MATERIALS
@login_required
def supplier_materials(request):
    if request.user.user_type != 'supplier':
        return redirect('login')

    materials = Material.objects.filter(supplier=request.user)
    return render(request, 'supplier_materials.html', {'materials': materials})

@login_required
def edit_material(request, id):
    material = get_object_or_404(Material,id=id,supplier=request.user)
    categories = Category.objects.all()
    if request.method == 'POST':
        # Store old quantity before updating
        old_quantity = material.quantity
        material.name = request.POST.get('name')
        material.price = request.POST.get('price')
        new_quantity = int(
            request.POST.get('quantity')
        )

        material.quantity = new_quantity

        material.description = request.POST.get(
            'description'
        )

        category_id = request.POST.get(
            'category'
        )

        material.category = Category.objects.get(
            id=category_id
        )

        if request.FILES.get('image'):
            material.image = request.FILES.get(
                'image'
            )

        # Save material first
        material.save()

        # ===========================
        # RESTOCK NOTIFICATION LOGIC
        # ===========================

        if old_quantity <= 0 and new_quantity > 0:

            subscribers = RestockNotification.objects.filter(
                material=material
            )

            for sub in subscribers:

                Notification.objects.create(

                    user=sub.customer,

                    message=
                    f"{material.name} is back in stock. "
                    f"Available quantity: {new_quantity}"

                )

            # Remove subscriptions after notifying
            subscribers.delete()

        return redirect('supplier_materials')

    return render(request,'edit_material.html',{
            'material': material,
            'categories': categories
        }
    )

@login_required
def delete_material(request, id):

    material = get_object_or_404(
        Material,
        id=id,
        supplier=request.user
    )

    material.delete()

    return redirect('supplier_materials')


# CUSTOMER VIEW MATERIALS
@login_required
def customer_materials(request):
    materials = Material.objects.all()
    categories = Category.objects.all()

    query = request.GET.get('q')
    category_id = request.GET.get('category')
    filter_type = request.GET.get('filter')

    # 🔍 SEARCH
    if query:
        materials = materials.filter(name__icontains=query)

    # 📂 CATEGORY FILTER
    if category_id:
        materials = materials.filter(category_id=category_id)

    # 💰 SMART FILTER
    if filter_type == "cheap":
        materials = materials.order_by('price')
    elif filter_type == "costly":
        materials = materials.order_by('-price')

    return render(request, 'customer_materials.html', {
        'materials': materials,
        'categories': categories
    })



from django.shortcuts import *
from .models import *

@login_required
def material_detail(request,id):

    material = get_object_or_404(
        Material,
        id=id
    )

    reviews = MaterialReview.objects.filter(
        material=material
    ).order_by('-created_at')

    if request.method == 'POST':

        rating = request.POST.get('rating')
        review = request.POST.get('review')

        MaterialReview.objects.update_or_create(

            customer=request.user,
            material=material,

            defaults={

                'rating':rating,
                'review':review

            }

        )

        return redirect(
            'material_detail',
            id=material.id
        )

    return render(
        request,
        'material_detail.html',
        {
            'material':material,
            'reviews':reviews
        }
    )




#for admin
@login_required
def admin_materials(request):
    if not request.user.is_superuser:
        return redirect('login')

    materials = Material.objects.all()
    return render(request, 'admin_materials.html', {'materials': materials})






# VIEW ALL CATEGORIES
@login_required
def category_list(request):
    if not request.user.is_superuser:
        return redirect('login')

    categories = Category.objects.all()
    return render(request, 'category_list.html', {'categories': categories})


# ADD CATEGORY
@login_required
def add_category(request):
    if not request.user.is_superuser:
        return redirect('login')

    if request.method == 'POST':
        name = request.POST.get('name')
        Category.objects.create(name=name)
        return redirect('category_list')

    return render(request, 'add_category.html')


# EDIT CATEGORY
@login_required
def edit_category(request, id):
    if not request.user.is_superuser:
        return redirect('login')

    category = get_object_or_404(Category, id=id)

    if request.method == 'POST':
        category.name = request.POST.get('name')
        category.save()
        return redirect('category_list')

    return render(request, 'edit_category.html', {'category': category})


# DELETE CATEGORY
@login_required
def delete_category(request, id):
    if not request.user.is_superuser:
        return redirect('login')

    category = get_object_or_404(Category, id=id)
    category.delete()
    return redirect('category_list')





from .models import Material, Cart, Order

# ADD TO CART
@login_required
def add_to_cart(request, id):
    material = Material.objects.get(id=id)

    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        material=material
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    return redirect('view_cart')


# VIEW CART
@login_required
def view_cart(request):

    cart_items = Cart.objects.filter(
        user=request.user
    )

    total = 0

    for item in cart_items:

        item.subtotal = (
            item.material.price *
            item.quantity
        )

        total += item.subtotal

    return render(
        request,
        'view_cart.html',
        {
            'cart_items':cart_items,
            'total':total
        }
    )

# INCREASE QUANTITY
@login_required
def increase_qty(request, id):
    item = Cart.objects.get(id=id)
    item.quantity += 1
    item.save()
    return redirect('view_cart')


# DECREASE QUANTITY
@login_required
def decrease_qty(request, id):
    item = Cart.objects.get(id=id)

    if item.quantity > 1:
        item.quantity -= 1
        item.save()
    else:
        item.delete()

    return redirect('view_cart')


# REMOVE ITEM
@login_required
def remove_item(request, id):
    item = Cart.objects.get(id=id)
    item.delete()
    return redirect('view_cart')


@login_required
def place_order(request):

    cart_items = Cart.objects.filter(user=request.user)

    created_orders = []

    for item in cart_items:

        material = item.material

        if material.quantity >= item.quantity:

            order = Order.objects.create(
                user=request.user,
                material=material,
                quantity=item.quantity,
                total_price=material.price * item.quantity,
                status="Pending"
            )

            created_orders.append(order)

    if created_orders:
        return redirect('fake_payment', created_orders[0].id)
    messages.error(
        request,
        "No items available in stock. Order the available stock and Click Notify Me to get notification on we Update Stock"
    )

    return redirect('view_cart')
    



@login_required
def payment_failed(request, order_id):

    order = Order.objects.get(id=order_id)

    order.payment_status = "Failed"

    order.save()

    return redirect('view_cart')




# SUPPLIER VIEW ORDERS
@login_required
def supplier_orders(request):
    orders = Order.objects.filter(material__supplier=request.user)

    return render(request, 'supplier_orders.html', {'orders': orders})

# ACCEPT ORDER
@login_required
def accept_order(request,id):

    order = Order.objects.get(id=id)

    # ONLINE PAYMENT FLOW

    if order.payment_status=="Paid":

        order.status="Completed"

    # COD FLOW

    elif order.payment_status=="COD":

        order.status="Accepted"

    order.save()

    return redirect('supplier_orders')


# REJECT ORDER
@login_required
def reject_order(request, id):
    order = Order.objects.get(id=id)
    order.status = "Rejected"
    order.save()
    return redirect('supplier_orders')

@login_required
def complete_delivery(request,id):
    
    order = Order.objects.get(id=id)

    order.status="Delivered"

    order.save()

    return redirect('supplier_orders')



@login_required
def cod_paid(request, id):

    order = Order.objects.get(id=id)

    order.status = "Delivered"

    order.save()

    return redirect('supplier_orders')

@login_required
def my_orders(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'my_orders.html', {'orders': orders})






from django.db.models import Avg
from accounts.models import CustomUser
from .models import SupplierRating

@login_required
def all_suppliers(request):

    suppliers = CustomUser.objects.filter(
        user_type='supplier',
        is_approved=True
    )

    supplier_data = []

    for supplier in suppliers:

        avg_rating = SupplierRating.objects.filter(
            supplier=supplier
        ).aggregate(avg=Avg('rating'))['avg']

        supplier_data.append({
            'supplier': supplier,
            'avg_rating': round(avg_rating or 0, 1)
        })

    return render(request, 'all_suppliers.html', {
        'supplier_data': supplier_data
    })

@login_required
def rate_supplier(request, id):

    if request.user.user_type != 'customer':
        return redirect('login')

    supplier = get_object_or_404(
        CustomUser,
        id=id,
        user_type='supplier'
    )

    if request.method == 'POST':

        rating = request.POST.get('rating')
        review = request.POST.get('review')

        SupplierRating.objects.update_or_create(
            customer=request.user,
            supplier=supplier,
            defaults={
                'rating': rating,
                'review': review
            }
        )

        return redirect('all_suppliers')

    return render(request, 'rate_supplier.html', {
        'supplier': supplier
    })


from django.shortcuts import *
from .models import *

@login_required
def add_material_review(request,id):

    material = get_object_or_404(
        Material,
        id=id
    )

    if request.method == 'POST':

        rating = request.POST.get('rating')
        review = request.POST.get('review')

        MaterialReview.objects.update_or_create(

            customer=request.user,
            material=material,

            defaults={

                'rating':rating,
                'review':review

            }
        )

        return redirect('customer_home')

    return render(
        request,
        'add_material_review.html',
        {'material':material}
    )




from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from django.http import HttpResponse
from django.shortcuts import get_object_or_404


@login_required
def download_invoice(request, id):

    order = get_object_or_404(
        Order,
        id=id,
        user=request.user
    )

    response = HttpResponse(
        content_type='application/pdf'
    )

    response[
        'Content-Disposition'
    ] = f'attachment; filename=invoice_{order.id}.pdf'

    doc = SimpleDocTemplate(response)

    styles = getSampleStyleSheet()

    elements = []

    title = Paragraph(
        "<b>CIVILFIND</b>",
        styles['Title']
    )

    subtitle = Paragraph(
        "Construction Material Marketplace",
        styles['Normal']
    )

    elements.append(title)
    elements.append(subtitle)
    elements.append(Spacer(1,20))

    invoice_info = [
        ["Invoice No", f"INV-{order.id}"],
        ["Customer", order.user.username],
        ["Supplier", order.material.supplier.username],
        ["Payment Status", order.payment_status]
    ]

    table = Table(invoice_info)

    table.setStyle(TableStyle([

        ('BACKGROUND',(0,0),(-1,0),colors.lightgrey),

        ('GRID',(0,0),(-1,-1),1,colors.black),

        ('FONTNAME',(0,0),(-1,-1),'Helvetica-Bold')

    ]))

    elements.append(table)

    elements.append(Spacer(1,20))

    product_table = Table([

        [
            "Material",
            "Quantity",
            "Unit Price",
            "Total"
        ],

        [
            order.material.name,
            order.quantity,
            f"₹{order.material.price}",
            f"₹{order.total_price}"
        ]

    ])

    product_table.setStyle(TableStyle([

        ('BACKGROUND',(0,0),(-1,0),colors.grey),

        ('TEXTCOLOR',(0,0),(-1,0),colors.whitesmoke),

        ('GRID',(0,0),(-1,-1),1,colors.black),

        ('ALIGN',(0,0),(-1,-1),'CENTER')

    ]))

    elements.append(product_table)

    elements.append(Spacer(1,30))

    total = Paragraph(

        f"<b>Grand Total : ₹{order.total_price}</b>",

        styles['Heading2']
    )

    elements.append(total)

    elements.append(Spacer(1,20))

    thanks = Paragraph(

        "Thank you for shopping with CivilFind.",

        styles['Normal']
    )

    elements.append(thanks)

    doc.build(elements)

    return response


from django.db.models import Sum, Count
from django.contrib.auth.decorators import login_required

@login_required
def supplier_revenue(request):

    if request.user.user_type != "supplier":
        return redirect("login")

    orders = Order.objects.filter(
        material__supplier=request.user,
        payment_status="Paid"
    )

    total_revenue = orders.aggregate(
        total=Sum('total_price')
    )['total'] or 0

    total_orders = orders.count()

    delivered_orders = orders.filter(
        status="Delivered"
    ).count()

    pending_orders = orders.exclude(
        status="Delivered"
    ).count()

    context = {

        "total_revenue": total_revenue,
        "total_orders": total_orders,
        "delivered_orders": delivered_orders,
        "pending_orders": pending_orders
    }

    return render(
        request,
        "supplier_revenue.html",
        context
    )


from django.contrib import messages 
@login_required
def notify_me(request, id):

    material = get_object_or_404(
        Material,
        id=id
    )

    RestockNotification.objects.get_or_create(
        customer=request.user,
        material=material
    )

    messages.success(
        request,
        "You will be notified when the item is restocked."
    )

    return redirect(
        'customer_materials'
    )


@login_required
def notifications(request):

    notifications = Notification.objects.filter(
        user=request.user
    ).order_by('-created_at')

    return render(
        request,
        'notifications.html',
        {
            'notifications': notifications
        }
    )







# Chat Bot For all Page









from textblob import TextBlob
from django.http import JsonResponse
from django.http import JsonResponse
from django.db.models import Avg, Sum
from nltk.tokenize import word_tokenize

from .models import (
    Material,
    Category,
    MaterialReview,
    SupplierRating,
    Order
)

from .gemini import ask_gemini

import nltk
from nltk.tokenize import word_tokenize

def chatbot_response(request):

    query = request.GET.get("q", "").lower().strip()

    if not query:
        return JsonResponse({
            "response": "Please ask a question."
        })

    try:

        # -------------------------
        # Greetings
        # -------------------------

        greetings = [
            "hi",
            "hello",
            "hey",
            "hai"
        ]

        if any(word in query for word in greetings):

            categories = list(
                Category.objects.values_list(
                    "name",
                    flat=True
                )
            )

            return JsonResponse({

                "response":
                "Hello 👋 How can I help you?",

                "categories":
                categories
            })

        # -------------------------
        # Find Category
        # -------------------------

        matched_category = None

        for category in Category.objects.all():

            if category.name.lower() in query:

                matched_category = category
                break

        # -------------------------
        # BEST PRODUCT
        # -------------------------

        if matched_category and "best" in query:

            best_material = None
            best_score = 0

            materials = Material.objects.filter(
                category=matched_category
            )

            for material in materials:

                product_rating = MaterialReview.objects.filter(
                    material=material
                ).aggregate(
                    avg=Avg("rating")
                )["avg"] or 0

                supplier_rating = SupplierRating.objects.filter(
                    supplier=material.supplier
                ).aggregate(
                    avg=Avg("rating")
                )["avg"] or 0

                sales = Order.objects.filter(
                    material=material
                ).aggregate(
                    total=Sum("quantity")
                )["total"] or 0

                score = (
                    product_rating * 5
                    + supplier_rating * 3
                    + sales * 0.1
                )

                if score > best_score:

                    best_score = score
                    best_material = material

            if best_material:

                return JsonResponse({

                    "response":
                    f"{best_material.name} is currently our best rated {matched_category.name}.",

                    "materials": [

                        {
                            "name":
                            best_material.name,

                            "price":
                            best_material.price,

                            "category":
                            best_material.category.name,

                            "supplier":
                            best_material.supplier.username
                        }
                    ]
                })

        # -------------------------
        # CHEAPEST PRODUCT
        # -------------------------

        if matched_category and any(
            word in query
            for word in [
                "cheap",
                "cheapest",
                "budget",
                "lowest"
            ]
        ):

            materials = Material.objects.filter(
                category=matched_category
            ).order_by("price")[:5]

            result = []

            for m in materials:

                result.append({

                    "name": m.name,
                    "price": m.price,
                    "category": m.category.name,
                    "supplier": m.supplier.username
                })

            return JsonResponse({

                "response":
                f"Here are the cheapest {matched_category.name} products.",

                "materials":
                result
            })

        # -------------------------
        # TOP SELLING
        # -------------------------

        if (
            "top selling" in query or
            "best selling" in query
        ):

            materials = Material.objects.annotate(
                total_sales=Sum("order__quantity")
            ).order_by("-total_sales")[:5]

            result = []

            for m in materials:

                result.append({

                    "name": m.name,
                    "price": m.price,
                    "category": m.category.name,
                    "supplier": m.supplier.username
                })

            return JsonResponse({

                "response":
                "Top selling products.",

                "materials":
                result
            })
        

        construction_questions = [

            "what",
            "why",
            "how",
            "difference",
            "explain",
            "advantages",
            "disadvantages",
            "benefits",
            "uses"
        ]

        if any(word in query for word in construction_questions):

            answer = ask_gemini(query)

            return JsonResponse({

                "response": answer
            })

        # -------------------------
        # CATEGORY SEARCH
        # -------------------------

        if matched_category:

            materials = Material.objects.filter(
                category=matched_category
            )

            if not materials.exists():

                return JsonResponse({

                    "response":
                    f"Sorry, no materials are currently available in the {matched_category.name} category."
                })

            result = []

            for m in materials:

                result.append({

                    "name": m.name,
                    "price": m.price,
                    "category": m.category.name,
                    "supplier": m.supplier.username
                })

            return JsonResponse({

                "response":
                f"{matched_category.name} products found.",

                "materials":
                result
            })

        # -------------------------
        # GEMINI FALLBACK
        # -------------------------

        answer = ask_gemini(query)

        return JsonResponse({

            "response":
            answer
        })

    except Exception as e:

        return JsonResponse({

            "response":
            str(e)
        })