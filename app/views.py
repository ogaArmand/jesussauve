from django.shortcuts import render, get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
import hashlib
import requests
from django.conf import settings
from django.core.cache import cache
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import*

from .serializers import (
    ContentItemSerializer, SimpleContentSerializer,
    ConversionSerializer, ContactMessageSerializer, DeviceLanguageSerializer
)


def home(request):
    # page d'accueil simple — tu peux rediriger vers messages_list si tu préfères
    return render(request, 'home.html')


# -- Lists for content by type (limit 10 by default) --
class ContentListView(generics.ListAPIView):
    permission_classes = [AllowAny]
    serializer_class = SimpleContentSerializer

    def get_queryset(self):
        item_type = self.kwargs.get('type')
        limit = int(self.request.query_params.get('limit', 10))
        return ContentItem.objects.filter(type=item_type).order_by('-created_at')[:limit]

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx.update({'request': self.request})
        return ctx

# -- Detail view both for mobile if needed --
class ContentDetailView(generics.RetrieveAPIView):
    permission_classes = [AllowAny]
    serializer_class = ContentItemSerializer
    queryset = ContentItem.objects.all()

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx.update({'request': self.request})
        return ctx

# -- Create / submit conversion (accepter Jésus-Christ) --
class ConversionCreateView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = ConversionSerializer
    queryset = Conversion.objects.all()

# -- Contact form submit --
class ContactCreateView(generics.CreateAPIView):
    permission_classes = [AllowAny]
    serializer_class = ContactMessageSerializer
    queryset = ContactMessage.objects.all()

# -- Language endpoints --
@api_view(['GET'])
@permission_classes([AllowAny])
def languages_list(request):
    # liste simple - tu peux étendre
    langs = [
        {'code': 'fr', 'label': 'Français'},
        {'code': 'en', 'label': 'English'},
    ]
    return Response(langs)


# app/views.py
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework import status
from rest_framework.response import Response
from django.utils.translation import get_language_from_request
from .models import DeviceLanguage
from .serializers import DeviceLanguageSerializer

# facultatif : liste des langues supportées (ISO codes)
SUPPORTED_LANGUAGES = {'fr','en','es','pt','de','ar'}  # adapte si nécessaire

@api_view(['POST'])
@permission_classes([AllowAny])
def set_device_language(request):
    """
    POST payload: { "device_id": "unique-device-id", "language": "fr" }
    Accept header fallback: header 'Accept-Language' or header 'X-Device-Id'
    """
    data = request.data or {}
    # device_id peut venir soit du body, soit d'un header X-Device-Id
    device_id = data.get('device_id') or request.headers.get('X-Device-Id')
    # language prioritairement body, sinon Accept-Language header, sinon None
    language = data.get('language')
    if not language:
        # get_language_from_request essaie d'extraire la langue du header Accept-Language
        language = get_language_from_request(request)
        # get_language_from_request renvoie 'en-us' par ex., on simplifie à 'en'
        if language and '-' in language:
            language = language.split('-')[0]

    if not device_id or not language:
        return Response(
            {'detail': 'device_id and language are required (or provide Accept-Language header).'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # normaliser language
    language = language.lower()
    if SUPPORTED_LANGUAGES and language not in SUPPORTED_LANGUAGES:
        # fallback si langue inconnue
        language = 'fr'

    obj, created = DeviceLanguage.objects.update_or_create(
        device_id=device_id,
        defaults={'language': language}
    )
    serializer = DeviceLanguageSerializer(obj)
    return Response(serializer.data, status=status.HTTP_200_OK if not created else status.HTTP_201_CREATED)



@api_view(['GET'])
def get_device_language(request):
    device_id = request.GET.get('device_id')
    try:
        device = DeviceLanguage.objects.get(device_id=device_id)
        print(device_id)
        return Response({
            "language": device.language,
            "device_id": device_id
        })
    except DeviceLanguage.DoesNotExist:
        return Response({"language": "fr", "device_id": device_id})

    
# @api_view(['POST'])
# @permission_classes([AllowAny])
# def set_device_language(request):
#     """
#     POST payload: { "device_id": "unique-device-id", "language": "fr" }
#     """
#     data = request.data
#     device_id = data.get('device_id')
#     language = data.get('language')
#     if not device_id or not language:
#         return Response({'detail': 'device_id and language are required.'}, status=status.HTTP_400_BAD_REQUEST)
#     obj, created = DeviceLanguage.objects.update_or_create(
#         device_id=device_id,
#         defaults={'language': language}
#     )
#     serializer = DeviceLanguageSerializer(obj)
#     return Response(serializer.data)

# -- Share endpoint: donne un message et liens pour partage mobile --
@api_view(['GET'])
@permission_classes([AllowAny])
def share_info(request):
    # Personnalise selon stores + message
    payload = {
        "title": "JESUS SAUVE",
        "text": "Découvre l'application JESUS SAUVE — méditations, miracles et plus. Télécharger maintenant !",
        "play_store": "https://play.google.com/store/apps/details?id=com.example.jesus_sauve",
        "app_store": "https://apps.apple.com/app/idXXXXXXXXX",
        "referral_code": request.query_params.get('ref', None)
    }
    return Response(payload)





# def messages_list(request):
#     items = ContentItem.objects.filter(type='message').first()
#     itemdetail = ContentItemDetail.objects.filter(contentitem=items)
#     context = {
#         'items': items,
#         'itemdetail': itemdetail,
#     }
#     return render(request, 'messages/list.html', context)

# import deepl
# def _translate(text,lang):
#     auth_key =settings.DEEPL_API_KEY
#     deepl_client = deepl.DeepLClient(auth_key)

#     result = deepl_client.translate_text(text, target_lang=lang)
#     print(result.text)
#     return result.text

# _translate("Aucun message disponible.","EN-US")

# from app.utils.deepl_translate import DeepLTranslator
# t = DeepLTranslator()
# print("client:", bool(t.client))
# print(t.translate("Bonjour tout le monde", target_lang="EN-US"))


# def messages_list(request):
#     lang = 'EN-US'

#     items = ContentItem.objects.filter(type='message').first()
#     itemdetail = ContentItemDetail.objects.filter(contentitem=items)

#     # Traduction uniquement si ≠ FR
#     if lang != "FR":
#         # Traduire le titre / description de l'item principal
#         if items:
#             items.description = _translate(items.description, lang)

#         # Traduire les détails
#         for it in itemdetail:

#             it.theme = _translate(it.theme, lang)
#             it.nombre_verset = _translate(it.nombre_verset, lang)
#             it.description = _translate(it.description, lang)

#     context = {
#         'items': items,
#         'itemdetail': itemdetail,
#         'device_id': "a7597a8a679fa247"
#     }
#     return render(request, 'messages/list.html', context)

def messages_list(request):
    # récupérer device_id depuis l'URL (GET)
 
    device_id = request.GET.get("device_id", None) or request.session.get("device_id", None)
 
    language = ""
    if device_id:
        try:
            device = DeviceLanguage.objects.get(device_id=device_id)
            language = device.language
            request.session['language'] = language
            request.session['device_id'] = device_id
        except DeviceLanguage.DoesNotExist:
            pass

    items = ContentItem.objects.filter(type='message').first()
    itemdetail = ContentItemDetail.objects.filter(contentitem=items)

    context = {
        'items': items,
        'itemdetail': itemdetail,
        'device_id': device_id,
        'language': language
    }
    return render(request, 'messages/list.html', context)


import re
from django.shortcuts import render, get_object_or_404
# from .models import ContentItemdetail, VersetsBibliques

def chunk_text(text, max_len=300):
    """Coupe proprement `text` en segments <= max_len, en coupant de préférence sur un espace."""
    if not text:
        return []
    text = text.strip()
    if len(text) <= max_len:
        return [text]
    parts = []
    start = 0
    n = len(text)
    while start < n:
        end = min(start + max_len, n)
        if end < n:
            m = text.rfind(' ', start, end)
            if m > start:
                end = m
        seg = text[start:end].strip()
        if seg:
            parts.append(seg)
        start = end
        while start < n and text[start].isspace():
            start += 1
    return parts

def messages_detail(request, pk):
    """
    Prépare les slides en scindant le champ `passage`.
    La référence est ajoutée uniquement à la dernière slide correspondant à ce passage.
    Si la langue active n'est pas 'fr', utilise les champs *_deepl si présents.
    """
    contentitemdetail = get_object_or_404(ContentItemDetail, pk=pk)
    versets= VersetBiblique.objects.filter(content_detail=contentitemdetail).order_by('ordre')

    slides = []
    MAX_CHARS = 250  # ajuste selon rendu mobile

    # détermine langue active (middleware doit définir request.LANGUAGE_CODE)
    lang = getattr(request, 'LANGUAGE_CODE', 'fr')
    use_deepl = (lang and lang.lower() != 'fr')

    verset_idx = 0
    for v in versets:
        verset_idx += 1
        # choisir champs selon la langue
        title = getattr(v, 'titre_deepl', None) if use_deepl else getattr(v, 'titre', None)
        commentaire = getattr(v, 'commentaire_deepl', None) if use_deepl else getattr(v, 'commentaire', None)
        passage_raw = getattr(v, 'passage_deepl', None) if use_deepl else getattr(v, 'passage', None)
        reference_raw = getattr(v, 'reference_deepl', None) if use_deepl else getattr(v, 'reference', None)

        commentaire = (commentaire or "").strip()
        passage = (passage_raw or "").strip()
        reference = (reference_raw or "").strip()

        parts = chunk_text(passage, max_len=MAX_CHARS)

        # première slide : titre + commentaire + première partie du passage (si existe)
        first_slide = {
            'title': title or "",
            'lead': commentaire or "",
            'passage': parts[0] if parts else "",
            # référence mise seulement si il n'y a *aucune* autre partie (donc c'est la dernière)
            'reference': reference if len(parts) <= 1 else "",
            'show_number': True,
            'is_continuation': False,
            'original_verset_id': v.id,
            'number': verset_idx,
        }
        slides.append(first_slide)

        # slides de continuation : chaque part suivante ; référence seulement sur la toute dernière
        for idx, part in enumerate(parts[1:], start=1):
            is_last_part = (idx == len(parts)-1)
            slides.append({
                'title': '',            # pas de titre sur continuation
                'lead': '',             # pas de commentaire sur continuation
                'passage': part,
                'reference': reference if is_last_part else "",
                'show_number': False,
                'is_continuation': True,
                'original_verset_id': v.id,
                'number': verset_idx,
            })

        # cas spécial : pas de passage mais il peut y avoir une référence -> déjà traitée dans first_slide

    # background image path (fournie par toi)
    bg_image_path = '/mnt/data/a004bf08-f2a7-4a08-95ab-cab0da852966.png'

    return render(request, 'messages/detail.html', {
        'contentitemdetail_instance': contentitemdetail,
        'slides': slides,
        'language': lang,
        'bg_image_path': bg_image_path,
    })


# def messages_detail(request, pk):
#     language = request.session.get("language")
#     print(language)
#     contentitemdetail_instance = get_object_or_404(ContentItemDetail, pk=pk)
#     # si tu utilises related_name='details':
#     items= VersetBiblique.objects.filter(content_detail=contentitemdetail_instance).order_by('ordre')
#     return render(request, 'messages/detail.html', {'items': items,'contentitemdetail_instance':contentitemdetail_instance,'language':language})

def miracles_list(request):
    items = ContentItem.objects.filter(type='miracle').order_by('-date_creation')[:50]
    return render(request, 'miracles/list.html', {'items': items})

def miracles_detail(request, pk):
    item = get_object_or_404(ContentItem, pk=pk, type='miracle')
    return render(request, 'miracles/detail.html', {'item': item})

def bonus_list(request):
    items = ContentItem.objects.filter(type='bonus').order_by('-date_creation')[:50]
    return render(request, 'bonus/list.html', {'items': items})

def bonus_detail(request, pk):
    item = get_object_or_404(ContentItem, pk=pk, type='bonus')
    return render(request, 'bonus/detail.html', {'item': item})






