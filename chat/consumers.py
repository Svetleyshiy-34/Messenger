import json

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.utils import timezone

from .models import Room, Message


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_id = self.scope['url_route']['kwargs']['room_id']
        self.group_name = f'chat_{self.room_id}'

        if not self.scope['user'].is_authenticated:
            await self.close()
            return

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        text = data.get('text', '').strip()
        if not text:
            return

        message = await self.save_message(text)
        await self.channel_layer.group_send(
            self.group_name,
            {
                'type': 'chat_message',
                'username': self.scope['user'].username,
                'text': message.text,
                'time': timezone.localtime(message.created_at).strftime('%H:%M'),
            },
        )

    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'username': event['username'],
            'text': event['text'],
            'time': event['time'],
        }))

    @database_sync_to_async
    def save_message(self, text):
        room = Room.objects.get(id=self.room_id)
        return Message.objects.create(room=room, user=self.scope['user'], text=text)