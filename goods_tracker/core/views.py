from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404

from .forms import SignUpForm, ComplaintForm
from .models import Order, Complaint


def home(request):
    return render(request, 'core/home.html')


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome! Your account has been created.')
            return redirect('dashboard')
    else:
        form = SignUpForm()
    return render(request, 'registration/signup.html', {'form': form})


@login_required
def dashboard(request):
    orders = request.user.orders.all()
    complaints = request.user.complaints.all()[:5]
    return render(request, 'core/dashboard.html', {
        'orders': orders,
        'complaints': complaints,
    })


@login_required
def order_detail(request, tracking_number):
    order = get_object_or_404(Order, tracking_number=tracking_number, customer=request.user)
    timeline = ['pending', 'processing', 'shipped', 'delivered']
    current_index = timeline.index(order.status) if order.status in timeline else -1
    return render(request, 'core/order_detail.html', {
        'order': order,
        'timeline': timeline,
        'current_index': current_index,
    })


@login_required
def complaint_list(request):
    complaints = request.user.complaints.all()
    return render(request, 'core/complaints_list.html', {'complaints': complaints})


@login_required
def complaint_new(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST, customer=request.user)
        if form.is_valid():
            complaint = form.save(commit=False)
            complaint.customer = request.user
            complaint.save()
            messages.success(request, f'Complaint {complaint.reference} submitted.')
            return redirect('complaint_list')
    else:
        form = ComplaintForm(customer=request.user)
    return render(request, 'core/complaint_form.html', {'form': form})
