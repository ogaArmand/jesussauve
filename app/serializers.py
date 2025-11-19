from rest_framework import serializers
from .models import ContentItem, Conversion, ContactMessage, DeviceLanguage

class ContentItemSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ContentItem
        fields = ['id', 'type', 'libelle', 'description', 'image_url', 'date_creation']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        elif obj.image:
            return obj.image.url
        return None

class SimpleContentSerializer(serializers.ModelSerializer):
    image_url = serializers.SerializerMethodField()

    class Meta:
        model = ContentItem
        fields = ['id', 'libelle', 'image_url']

    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        elif obj.image:
            return obj.image.url
        return None

class ConversionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Conversion
        fields = ['id', 'nom', 'email', 'telephone', 'ville', 'message', 'language', 'date_creation']

class ContactMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ContactMessage
        fields = ['id', 'nom', 'email', 'sujet', 'message', 'date_creation']

class DeviceLanguageSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeviceLanguage
        fields = ['device_id', 'language', 'date_modif']
