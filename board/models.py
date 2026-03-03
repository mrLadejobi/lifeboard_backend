from django.db import models
from django.contrib.auth.models import User

class Message(models.Model):
    
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='messages')
    
    
    content = models.TextField()
    
    
    link = models.URLField(blank=True, null=True)
    
    
    is_private = models.BooleanField(default=False)
    hugs = models.ManyToManyField(User, related_name='hugged_messages', blank=True)
    
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        # Ensures the newest messages always show up first at the top of the feed
        ordering = ['-created_at']

    def __str__(self):
        # This makes it readable in the Django admin panel
        status = "Private 🔒" if self.is_private else "Public 🌍"
        return f"{self.sender.username} - {status}"
    

class Reply (models.Model):
    message = models.ForeignKey(Message, on_delete=models.CASCADE, related_name='replies')

    sender = models.ForeignKey(User, on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta: 
        ordering = ['created_at']


    def __str__(self):
        return f"Reply by {self.sender.username} to Message {self.message.id}"