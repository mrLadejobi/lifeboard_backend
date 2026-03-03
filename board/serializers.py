from rest_framework import serializers
from .models import Message, Reply


class ReplySerializer(serializers.ModelSerializer):
    sender = serializers.StringRelatedField()
    timestamp = serializers.SerializerMethodField()

    class Meta:
        model = Reply
        fields = ['id', 'sender', 'content', 'timestamp']

    def get_timestamp(self, obj):
        # Slightly shorter timestamp format for replies
        return obj.created_at.strftime("%b %d at %I:%M %p")

class MessageSerializer(serializers.ModelSerializer):
    
    sender = serializers.StringRelatedField() 
    timestamp = serializers.SerializerMethodField()
    replies = ReplySerializer(many=True, read_only=True)
    hug_count = serializers.SerializerMethodField()
    hugged_by = serializers.StringRelatedField(many=True, source='hugs')

    class Meta:
        model = Message
        fields = ['id', 'sender', 'content', 'link', 'is_private', 'timestamp', 'replies', 'hug_count', 'hugged_by']

    def get_timestamp(self, obj):
        return obj.created_at.strftime("%B %d, %Y at %I:%M %p")
    
    def get_hug_count(self, obj):
        return obj.hugs.count()