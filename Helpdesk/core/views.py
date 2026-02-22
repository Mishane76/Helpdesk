from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.contrib import messages
from apps.tickets.models import Ticket, Category

User = get_user_model()


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, "home.html")


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f"Vítejte zpět, {user.first_name or user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Nesprávné uživatelské jméno nebo heslo.")

    return render(request, "login.html")


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')

        if password != password2:
            messages.error(request, "Hesla se neshodují.")
            return render(request, "register.html")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Uživatelské jméno již existuje.")
            return render(request, "register.html")

        if User.objects.filter(email=email).exists():
            messages.error(request, "E-mail je již registrován.")
            return render(request, "register.html")

        user = User.objects.create_user(
            username=username,
            email=email,
            password=password,
            role=User.Role.CLIENT
        )
        messages.success(request, "Registrace úspěšná! Nyní se přihlaste.")
        return redirect('login')

    return render(request, "register.html")


def logout_view(request):
    logout(request)
    messages.success(request, "Byli jste odhlášeni.")
    return redirect('home')


@login_required(login_url='login')
def dashboard(request):
    context = {}

    if request.user.role == User.Role.CLIENT:
        context['tickets'] = Ticket.objects.filter(created_by=request.user).order_by('-created_at')[:10]
        context['open_count'] = Ticket.objects.filter(
            created_by=request.user,
            status=Ticket.Status.OPEN
        ).count()
        context['template'] = 'dashboard_client.html'

    elif request.user.role == User.Role.TECHNICIAN:
        context['assigned'] = Ticket.objects.filter(assigned_to=request.user).order_by('-created_at')[:10]
        context['open'] = Ticket.objects.filter(
            assigned_to=request.user,
            status=Ticket.Status.OPEN
        ).count()
        context['resolved'] = Ticket.objects.filter(
            assigned_to=request.user,
            status=Ticket.Status.RESOLVED
        ).count()
        context['template'] = 'dashboard_technician.html'

    elif request.user.role == User.Role.ADMIN:
        context['total_tickets'] = Ticket.objects.count()
        context['open_tickets'] = Ticket.objects.filter(status=Ticket.Status.OPEN).count()
        context['assigned_tickets'] = Ticket.objects.filter(status=Ticket.Status.ASSIGNED).count()
        context['resolved_tickets'] = Ticket.objects.filter(status=Ticket.Status.RESOLVED).count()
        context['template'] = 'dashboard_admin.html'

    return render(request, context.get('template', 'dashboard.html'), context)


@login_required(login_url='login')
def ticket_list(request):
    tickets = Ticket.objects.all().order_by('-created_at')

    # Filtry
    status_filter = request.GET.get('status')
    priority_filter = request.GET.get('priority')
    search = request.GET.get('q')

    if status_filter:
        tickets = tickets.filter(status=status_filter)
    if priority_filter:
        tickets = tickets.filter(priority=priority_filter)
    if search:
        tickets = tickets.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(id__icontains=search)
        )

    # Pro klienty jen jejich tikety
    if request.user.role == User.Role.CLIENT:
        tickets = tickets.filter(created_by=request.user)

    context = {
        'tickets': tickets,
        'statuses': Ticket.Status.choices,
        'priorities': Ticket.Priority.choices,
        'template': 'ticket_list.html'
    }

    return render(request, 'ticket_list.html', context)


@login_required(login_url='login')
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    # Permission check
    if request.user.role == User.Role.CLIENT and ticket.created_by != request.user:
        messages.error(request, "Nemáte přístup k tomuto tiketu.")
        return redirect('dashboard')

    if request.method == 'POST':
        message_text = request.POST.get('message')
        if message_text:
            from apps.tickets.models import TicketMessage
            TicketMessage.objects.create(
                ticket=ticket,
                user=request.user,
                message=message_text
            )
            messages.success(request, "Vaše zpráva byla přidána.")
            return redirect('ticket_detail', pk=pk)

    context = {
        'ticket': ticket,
        'messages': ticket.messages.all().order_by('created_at'),
    }

    return render(request, 'ticket_detail.html', context)


@login_required(login_url='login')
def ticket_create(request):
    if request.user.role not in [User.Role.CLIENT, User.Role.TECHNICIAN, User.Role.ADMIN]:
        messages.error(request, "Nemáte práva k vytvoření tiketu.")
        return redirect('dashboard')

    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        priority = request.POST.get('priority', Ticket.Priority.MEDIUM)
        category_id = request.POST.get('category')

        if not title or not description:
            messages.error(request, "Vyplňte všechna povinná pole.")
            return render(request, 'ticket_create.html', {'categories': Category.objects.filter(is_active=True)})

        category = None
        if category_id:
            category = get_object_or_404(Category, pk=category_id)

        ticket = Ticket.objects.create(
            title=title,
            description=description,
            priority=priority,
            category=category,
            created_by=request.user,
            status=Ticket.Status.OPEN
        )

        messages.success(request, f"Tiket #{ticket.pk} byl vytvořen.")
        return redirect('ticket_detail', pk=ticket.pk)

    context = {
        'categories': Category.objects.filter(is_active=True),
        'priorities': Ticket.Priority.choices,
    }

    return render(request, 'ticket_create.html', context)


@login_required(login_url='login')
def ticket_update(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)

    # Permission check - jen technici/admini
    if request.user.role not in [User.Role.TECHNICIAN, User.Role.ADMIN]:
        messages.error(request, "Nemáte práva k úpravě tiketu.")
        return redirect('ticket_detail', pk=pk)

    if request.method == 'POST':
        ticket.title = request.POST.get('title', ticket.title)
        ticket.description = request.POST.get('description', ticket.description)
        ticket.priority = request.POST.get('priority', ticket.priority)
        ticket.status = request.POST.get('status', ticket.status)

        assigned_id = request.POST.get('assigned_to')
        if assigned_id:
            ticket.assigned_to_id = assigned_id

        ticket.save()
        messages.success(request, "Tiket byl aktualizován.")
        return redirect('ticket_detail', pk=pk)

    context = {
        'ticket': ticket,
        'statuses': Ticket.Status.choices,
        'priorities': Ticket.Priority.choices,
        'technicians': User.objects.filter(role__in=[User.Role.TECHNICIAN, User.Role.ADMIN]).order_by('username'),
    }

    return render(request, 'ticket_update.html', context)


@login_required(login_url='login')
def categories_list(request):
    if request.user.role != User.Role.ADMIN:
        messages.error(request, "Přístup pouze pro adminy.")
        return redirect('dashboard')

    categories = Category.objects.all()
    context = {'categories': categories}
    return render(request, 'categories.html', context)
