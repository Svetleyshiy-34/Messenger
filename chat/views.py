from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .models import Room, Message


@login_required
def room_list(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        if name:
            room = Room.objects.create(name=name)
            room.members.add(request.user)
            return redirect('room', room_id=room.id)
    rooms = Room.objects.all()
    return render(request, 'chat/room_list.html', {'rooms': rooms})

@login_required
def room_detail(request, room_id):
    room = get_object_or_404(Room, id=room_id)
    room.members.add(request.user)

    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            Message.objects.create(room=room, user=request.user, text=text)
        return redirect('room', room_id=room.id)

    messages = room.messages.select_related('user')
    return render(request, 'chat/room.html', {'room': room, 'messages': messages})
