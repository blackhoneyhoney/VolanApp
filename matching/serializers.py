from rest_framework import serializers
from .models import Match


class MatchSerializer(serializers.ModelSerializer):
    user_from_name = serializers.CharField(source='user_from.get_full_name', read_only=True)
    user_to_name = serializers.CharField(source='user_to.get_full_name', read_only=True)

    class Meta:
        model = Match
        fields = '__all__'