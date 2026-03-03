import requests
from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth.models import User
from .models import Message, Reply
from .serializers import MessageSerializer, ReplySerializer


@api_view(['GET', 'POST'])
def message_board(request):
    if request.method == 'GET':
        # The frontend will tell us who is currently looking at the board
        username = request.query_params.get('user')
        
        if not username:
            return Response({"error": "Who is looking?"}, status=status.HTTP_400_BAD_REQUEST)

        # The Privacy Filter
        if username == 'Tryphena':
            # Tryphena gets everything
            messages = Message.objects.all()
        else:
            # Everyone else gets Public + their own Private messages
            messages = Message.objects.filter(is_private=False) | Message.objects.filter(is_private=True, sender__username=username)
            # Ensure the newest are still at the top after combining
            messages = messages.order_by('-created_at')
        
        serializer = MessageSerializer(messages, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        data = request.data
        sender_name = data.get('sender')
        
        try:
            user = User.objects.get(username=sender_name)
        except User.DoesNotExist:
            return Response({"error": "Friend not found."}, status=status.HTTP_404_NOT_FOUND)

        # 1. Create the message in the database
        is_private = data.get('is_private', False)
        message = Message.objects.create(
            sender=user,
            content=data.get('content'),
            link=data.get('link'),
            is_private=is_private
        )
        
        # 🌟 NEW: 2. Send the Telegram Notification
        bot_token = '8454378861:AAHfC4gfKonGke5s8acQwXFVQn-FxDw_3tE'
        chat_id = '-5150201117'
        
        # Customize the text based on whether it is a private prayer or a public update
        if is_private:
            notification_text = f"🔒 {sender_name} just dropped a private note for Tryphena in the Safe Space."
        else:
            notification_text = f"💌 {sender_name} just dropped a new note in the Safe Space! Go check it out."
            
        telegram_url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        
        try:
            # We tell Django to fire off the message to Telegram
            requests.post(telegram_url, data={'chat_id': chat_id, 'text': notification_text})
        except Exception as e:
            # If Telegram is down, we just print the error in the console 
            # so it doesn't crash the actual React app for the user!
            print("Telegram notification failed:", e)

        # 3. Send the success response back to React
        serializer = MessageSerializer(message)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
@api_view(['POST'])
def post_reply(request, message_id):
    try:
        # Find the parent message
        message = Message.objects.get(id=message_id)
    except Message.DoesNotExist:
        return Response({"error": "Message not found."}, status=status.HTTP_404_NOT_FOUND)

    sender_name = request.data.get('sender')
    
    try:
        user = User.objects.get(username=sender_name)
    except User.DoesNotExist:
        return Response({"error": "Friend not found."}, status=status.HTTP_404_NOT_FOUND)

    # Create and save the reply
    reply = Reply.objects.create(
        message=message,
        sender=user,
        content=request.data.get('content')
    )
    
    serializer = ReplySerializer(reply)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


# 🌟 NEW SEPARATE VIEW FOR HUGS
@api_view(['POST'])
def toggle_hug(request, message_id):
    try:
        message = Message.objects.get(id=message_id)
        user = User.objects.get(username=request.data.get('sender'))
    except (Message.DoesNotExist, User.DoesNotExist):
        return Response({"error": "Not found."}, status=status.HTTP_404_NOT_FOUND)

    # If they already hugged it, remove the hug. Otherwise, add it!
    if user in message.hugs.all():
        message.hugs.remove(user)
    else:
        message.hugs.add(user)
        
    return Response({
        "hug_count": message.hugs.count(), # Added the missing comma here!
        "hugged_by": [u.username for u in message.hugs.all()]
    }, status=status.HTTP_200_OK)