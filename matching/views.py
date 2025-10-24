from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .services import MLMatcher
from .models import Match
from .serializers import MatchSerializer


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_recommendations(request):
    context = request.GET.get('context', 'friendship')
    limit = int(request.GET.get('limit', 10))

    matcher = MLMatcher()
    recommendations = matcher.find_recommendations(request.user, context, limit)

    for rec in recommendations:
        Match.objects.update_or_create(
            user_from=request.user,
            user_to=rec['user'],
            match_context=context,
            defaults={
                'match_score': rec['scores']['total_score'],
                'skill_match_score': rec['scores']['skill_score'],
                'interest_match_score': rec['scores']['interest_score'],
                'goal_match_score': rec['scores']['goal_score'],
                'location_match_score': rec['scores']['location_score'],
                'status': 'pending'
            }
        )

    return Response(recommendations)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def accept_match(request, match_id):
    try:
        match = Match.objects.get(id=match_id, user_to=request.user)
        match.status = 'accepted'
        match.save()
        return Response({'status': 'accepted'})
    except Match.DoesNotExist:
        return Response({'error': 'Match not found'}, status=404)