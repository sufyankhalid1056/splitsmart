from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from .models import User, Group, Expense, Payment, Participant
from decimal import Decimal

# Create your views here.
def index(request):
    if request.method == 'GET':
        context = {}
        if request.user.is_authenticated:
            user = User.objects.get(username=request.user.username)
            context['user'] = user
            return render(request, 'main/index.html', context)
        else:
            return render(request, 'main/index.html')

@login_required
def group(request, id):
    context = {}
    if request.method == 'GET':
        if request.user.is_authenticated:
            user = User.objects.get(username=request.user.username)
            context['user'] = user
            group = get_object_or_404(Group, id=id)
            context['group'] = group
            expenses = group.expenses.all()
            sum = 0
            for expense in expenses:
                sum += expense.amount
            context['sum'] = sum
            balances = group.balances()
            context['balances'] = balances
            settlements = group.settlement()
            context['settlements'] = settlements
            return render(request, 'main/group.html', context)
        else:
            return redirect('login')
        
@login_required
def joined_group_list(request):
    context = {}
    if request.method == 'GET':
        if request.user.is_authenticated:
            user = User.objects.get(username=request.user.username)
            context['user'] = user
            groups = Group.objects.filter(participants=user)
            context['groups'] = groups
            return render(request, 'main/joined_groups.html', context)
        else:
            return redirect('login')

@login_required
def group_add(request):
    context = {}
    if request.user.is_authenticated:    
        if request.method == 'POST':
            user = User.objects.get(username=request.user.username)
            context['user'] = user
            group_name = request.POST['name']
            group_description = request.POST['description']
            group = Group.objects.create(name=group_name, description=group_description)
            group.participants.add(user, through_defaults={'is_admin': True})
            group.save()
            return redirect('joined_groups')
        else:
            return render(request, 'main/group_add.html', context)
    return redirect('login')

@login_required
def join_group(request, group_id):
    context = {}
    if request.method == 'GET':
        if request.user.is_authenticated:
            user = User.objects.get(username=request.user.username)
            context['user'] = user
            group = get_object_or_404(Group, id=group_id)
            group.participants.add(user)
            group.save()
            return redirect('joined_groups')
        else:
            return redirect('login')
    return render(request, 'main/joined_groups.html', context)

@login_required
def expense(request, id):
    if request.method == "POST":
        if request.user.is_authenticated:
            payer = User.objects.get(username=request.user.username)
            context = {'payer': payer}
            group = get_object_or_404(Group, id=id)
            title = request.POST['title']
            amount = request.POST['amount']
            e = group.expenses.create(payer=payer, title=title, amount=amount)
            e.add_equal_shares()
            group.save()
            context['group'] = group
            return redirect('group', id=id)
        else:
            return redirect('login')
    return redirect('group', id=id)

@login_required
def delete_expense(request, id, e_id):
    if request.user.is_authenticated:
        group = get_object_or_404(Group, id=id)
        e = group.expenses.get(id=e_id)
        if request.user == e.payer:
            e.delete()
        return redirect('group', id=id)
    else:
        return redirect('login')

@login_required
def record_payment(request, group_id):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        group = get_object_or_404(Group, id=group_id)
        from_id = request.POST.get('from_user')
        to_id = request.POST.get('to_user')
        amt = request.POST.get('amount')

        try:
            participant = Participant.objects.get(group=group, user=request.user)
            is_admin = participant.is_admin
        except Participant.DoesNotExist:
            return redirect('group', id=group.id)

        if from_id and to_id and amt:
            from_user = get_object_or_404(User, id=from_id)
            to_user = get_object_or_404(User, id=to_id)
            if not (is_admin or request.user.id == from_user.id):
                return redirect('group', id=group.id)
            if not (group.participants.filter(id=from_user.id).exists() and group.participants.filter(id=to_user.id).exists()):
                return redirect('group', id=group.id)

            Payment.objects.create(group=group, from_user=from_user, to_user=to_user, amount=amt)
        return redirect('group', id=group.id)
    return redirect('index')


def custom_split(request, group_id):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return redirect('login')
        group = get_object_or_404(Group, id=group_id)
        payer = get_object_or_404(User, username=request.user.username)

        shares = {}
        total = 0
        for p in group.participants.all():
            key = f"amt_{p.id}"
            val = request.POST.get(key)
            if val:
                try:
                    amt = Decimal(val)
                except Exception:
                    amt = Decimal('0.00')
                if amt > 0:
                    shares[p] = amt
                    total += amt

        if shares:
            expense = Expense.objects.create(group=group, payer=payer, title='Custom split', amount=total)
            expense.add_custom_shares(shares)
        return redirect('group', id=group.id)
    return redirect('index')

def register_user(request):
    context = {}
    if request.method == 'GET':
        return render(request, 'main/register.html', context)
    elif request.method == 'POST':
        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        first_name = request.POST['firstname']
        last_name = request.POST['lastname']
        profile_image = request.POST['profile_image']
        if User.objects.filter(username=username).exists() or User.objects.filter(email=email).exists():
            context["message"] = "User already exists! Try changing username or email"
            return render(request, 'main/register.html', context)
        else:
            if password == confirm_password:
                user = User.objects.create_user(
                    username=username,
                    email=email, 
                    first_name=first_name, 
                    last_name=last_name,
                    password=password,
                    profile_image=profile_image
                )
                user.save()
                login(request, user)
                return redirect("index")
            context['message'] = "Passwords must match"
            return render(request, 'main/register.html', context)
            
           
        

def login_user(request):
    context = {}
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('index')
        else:
            context['message'] = "Invalid username or password."
            return render(request, 'main/login.html', context)
    else:
        return render(request, 'main/login.html', context)
    

def logout_user(request):
    logout(request)
    return redirect('index')

    
