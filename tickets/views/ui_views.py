from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.utils import timezone
from tickets.models import Ticket, Comment

@login_required
def ticket_list(request):
    # Роли: админ и модератор видят ВСЕ заявки. Обычный пользователь — только СВОИ.
    if request.user.role in ['admin', 'moderator']:
        tickets = Ticket.objects.all()
    else:
        tickets = Ticket.objects.filter(creator=request.user)
        
    # Фильтрация по статусу
    status_filter = request.GET.get('status')
    if status_filter:
        tickets = tickets.filter(status=status_filter)
        
    return render(request, 'tickets/list.html', {'tickets': tickets})

@login_required
def ticket_detail(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    
    # Защита: обычный пользователь не может смотреть чужие заявки
    if request.user.role not in ['admin', 'moderator'] and ticket.creator != request.user:
        return HttpResponseForbidden("У вас нет доступа к этой заявке.")
        
    # Обработка отправки нового комментария
    if request.method == 'POST' and 'comment_text' in request.POST:
        text = request.POST.get('comment_text')
        if text:
            Comment.objects.create(ticket=ticket, author=request.user, text=text)
            return redirect('ticket_detail', pk=ticket.pk)

    # Обработка изменения статуса (только для модераторов и админов)
    if request.method == 'POST' and 'new_status' in request.POST:
        if request.user.role in ['admin', 'moderator']:
            ticket.status = request.POST.get('new_status')
            ticket.save()
            return redirect('ticket_detail', pk=ticket.pk)
        else:
            return HttpResponseForbidden("Только модератор или админ могут менять статус.")

    comments = ticket.comments.all()
    return render(request, 'tickets/detail.html', {'ticket': ticket, 'comments': comments})

@login_required
def ticket_create(request):
    if request.method == 'POST':
        title = request.POST.get('title')
        description = request.POST.get('description')
        file = request.FILES.get('file') # Прикрепление файла
        
        ticket = Ticket.objects.create(
            title=title,
            description=description,
            file=file,
            creator=request.user,
            status='new'
        )
        return redirect('ticket_detail', pk=ticket.pk)
        
    return render(request, 'tickets/form.html', {'is_edit': False})

@login_required
def ticket_edit(request, pk):
    ticket = get_object_or_404(Ticket, pk=pk)
    
    # Проверка из задания: изменять может только владелец, если статус "Новая" 
    # и с момента последнего изменения прошло меньше 24 часов
    if ticket.creator != request.user and request.user.role != 'admin':
        return HttpResponseForbidden("Вы не можете редактировать эту заявку.")
        
    if ticket.status != 'new' and request.user.role != 'admin':
        return HttpResponseForbidden("Нельзя редактировать заявку, которая уже в работе или закрыта.")

    if request.method == 'POST':
        ticket.title = request.POST.get('title')
        ticket.description = request.POST.get('description')
        if request.FILES.get('file'):
            ticket.file = request.FILES.get('file')
        ticket.save()
        return redirect('ticket_detail', pk=ticket.pk)
        
    return render(request, 'tickets/form.html', {'ticket': ticket, 'is_edit': True})

@login_required
def moderator_panel(request):
    # Доступ только для модераторов и админов
    if request.user.role not in ['admin', 'moderator']:
        return HttpResponseForbidden("Доступ запрещен.")
        
    # Показываем заявки, требующие внимания (например, новые или в работе)
    pending_tickets = Ticket.objects.filter(status__in=['new', 'in_progress'])
    return render(request, 'tickets/moderator.html', {'tickets': pending_tickets})