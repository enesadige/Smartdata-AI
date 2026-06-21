from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from apps.datasets.models import AnalysisSession
from apps.profiling.models import ColumnProfile
from .models import AISuggestion
from .serializers import AISuggestionSerializer
from .services.ai_provider import get_ai_provider
from .services.prompt_builder import build_profile_prompt
from apps.core.api import success_response, error_response

class AIViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def _get_session(self, request, pk):
        return AnalysisSession.objects.get(pk=pk, user=request.user)

    @action(detail=True, methods=['post'], url_path='profile-comment')
    def profile_comment(self, request, pk=None):
        try:
            session = self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)

        profiles = ColumnProfile.objects.filter(analysis_session=session)
        prompt = build_profile_prompt(session.dataset, profiles)
        
        provider = get_ai_provider()
        comment = provider.generate_text(prompt)
        
        suggestion = AISuggestion.objects.create(
            analysis_session=session,
            step_name='profile',
            suggestion_text=comment
        )
        
        return success_response(AISuggestionSerializer(suggestion).data)

    @action(detail=True, methods=['get'])
    def suggestions(self, request, pk=None):
        try:
            self._get_session(request, pk)
        except AnalysisSession.DoesNotExist:
            return error_response("Oturum bulunamadı.", status_code=status.HTTP_404_NOT_FOUND)
        suggestions = AISuggestion.objects.filter(analysis_session_id=pk).order_by('-created_at')
        return success_response(AISuggestionSerializer(suggestions, many=True).data)
