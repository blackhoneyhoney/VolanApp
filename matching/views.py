from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .services import AdvancedMLMatcher
from .models import Match
from rest_framework.pagination import PageNumberPagination
from rest_framework import status


class RecommendationPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = 'page_size'
    max_page_size = 50


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def get_recommendations(request):
    context = request.GET.get('context', 'friendship')
    limit = int(request.GET.get('limit', 10))
    page = int(request.GET.get('page', 1))

    from .tasks import update_recommendations_for_user
    update_recommendations_for_user.delay(request.user.id)

    matcher = AdvancedMLMatcher()
    all_recommendations = matcher.find_recommendations(request.user, context, limit=50)

    paginator = RecommendationPagination()
    paginated_results = paginator.paginate_queryset(all_recommendations, request)

    for rec in paginated_results:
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

    return paginator.get_paginated_response(paginated_results)