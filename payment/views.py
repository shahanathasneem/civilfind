from django.shortcuts import render, redirect
from materials.models import Order, Cart
from .models import Payment
from django.contrib.auth.decorators import login_required
import razorpay
from django.conf import settings
from django.http import HttpResponse

@login_required
def make_payment(request,id):

    order = Order.objects.get(
        id=id,
        user=request.user
    )

    amount = int(order.total_price*100)

    if request.method=="POST":

        method=request.POST.get(
            "method"
        )

        # COD FLOW

        if method=="COD":

            order.payment_status="COD"

            order.save()

            return redirect(
                'my_orders'
            )

        # ONLINE FLOW

        request.session[
            'payment_method'
        ] = method

        return redirect(
            'razorpay_checkout',
            id=order.id
        )

    return render(
        request,
        'payment.html',
        {
            'order':order,
            'amount':order.total_price
        }
    )


@login_required
def razorpay_checkout(request,id):

    order = Order.objects.get(
        id=id
    )

    client = razorpay.Client(

        auth=(

            settings.RAZORPAY_KEY_ID,

            settings.RAZORPAY_KEY_SECRET
        )
    )

    razorpay_order = client.order.create({

        'amount':
        int(order.total_price*100),

        'currency':'INR',

        'payment_capture':'1'
    })

    return render(

        request,

        'razorpay_checkout.html',

        {

            'order':order,

            'razorpay_order_id':
            razorpay_order['id'],

            'razorpay_key':
            settings.RAZORPAY_KEY_ID,

            'amount':
            int(order.total_price*100)
        }
    )

@login_required
def payment_success(request,id):

    order = Order.objects.get(
        id=id,
        user=request.user
    )

    material = order.material

    if material.quantity < order.quantity:

        order.payment_status = "Failed"
        order.save()

        return HttpResponse(
            "Sorry, stock is no longer available."
        )

    order.payment_status = "Paid"
    order.save()

    material.quantity -= order.quantity
    material.save()

    Cart.objects.filter(
        user=request.user,
        material=material
    ).delete()

    Payment.objects.create(
        user=request.user,
        order=order,
        amount=order.total_price,
        payment_method="Razorpay",
        payment_status="Success"
    )

    return render(
        request,
        'payment_success.html'
    )