from rest_framework import serializers
from .models import Ticket, Comment

class CommentSerializer(serializers.ModelSerializer):
    author = serializers.ReadOnlyField(source='author.username')
    class _meta:
        model = Comment
        fields = '__all__'

class TicketSerializer(serializers.ModelSerializer):
    creator = serializers.ReadOnlyField(source='creator.username')
    comments = CommentSerializer(many=True, read_only=True)
    class Meta:
        model = Ticket
        fields = '__all__'