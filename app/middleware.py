# app/middleware.py
from django.utils import translation
from django.utils.deprecation import MiddlewareMixin
from .models import DeviceLanguage

class DeviceLanguageMiddleware(MiddlewareMixin):
    """
    Si request contient cookie 'device_id' et qu'on a une langue associée
    dans DeviceLanguage, on active cette langue pour la requête.
    """
    def process_request(self, request):
        device_id = request.COOKIES.get('device_id')
        if not device_id:
            return None

        try:
            dl = DeviceLanguage.objects.only('language').get(device_id=device_id)
        except DeviceLanguage.DoesNotExist:
            return None

        lang = dl.language or 'fr'
        # n'activer que si différent (optimisation)
        if translation.get_language() != lang:
            translation.activate(lang)
            request.LANGUAGE_CODE = lang
        return None

    def process_response(self, request, response):
        # s'assurer de désactiver après réponse — bonne pratique
        translation.deactivate()
        return response
