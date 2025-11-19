
from django.contrib import admin
from django.utils.html import format_html
from .models import ContentItem, ContentItemDetail, VersetBiblique, Conversion, ContactMessage, DeviceLanguage
from .forms import ContentItemForm, ContentItemDetailForm, VersetBibliqueForm

class VersetInline(admin.TabularInline):
    model = VersetBiblique
    form = VersetBibliqueForm
    extra = 1
    fields = ('estthese', 'titre', 'passage', 'reference', 'commentaire','ordre','couleur')

class ContentItemDetailInline(admin.TabularInline):
    model = ContentItemDetail
    form = ContentItemDetailForm
    extra = 1
    fields = ('theme','themereduit', 'nombre_verset', 'description', 'couleur','icone' , 'image','these','antithese')

@admin.register(ContentItem)
class ContentItemAdmin(admin.ModelAdmin):
    form = ContentItemForm
    list_display = ('id', 'type', 'libelle', 'image_preview', 'date_creation')
    list_filter = ('type', 'date_creation')
    search_fields = ('libelle', 'description')
    inlines = [ContentItemDetailInline]

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="60" />', obj.image.url)
        return "-"
    image_preview.short_description = "Image"

@admin.register(ContentItemDetail)
class ContentItemDetailAdmin(admin.ModelAdmin):
    form = ContentItemDetailForm
    list_display = ('id', 'contentitem', 'theme', 'image_preview', 'date_creation')
    inlines = [VersetInline]
    raw_id_fields = ('contentitem',)

    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="60" />', obj.image.url)
        return "-"
    image_preview.short_description = 'Image'



# ---------- ADMIN VERSETS BIBLIQUES ----------

@admin.register(VersetBiblique)
class VersetsBibliquesAdmin(admin.ModelAdmin):
    list_display = ('id', 'content_detail', 'titre', 'passage', 'reference', 'couleur')
    list_filter = ('couleur',)
    search_fields = ('titre', 'passage', 'reference')
    raw_id_fields = ('content_detail',)


# ---------- ADMIN CONVERSION ----------

@admin.register(Conversion)
class ConversionAdmin(admin.ModelAdmin):
    list_display = ('nom', 'email', 'telephone', 'ville', 'language', 'date_creation')
    search_fields = ('nom', 'email', 'message')
    list_filter = ('language', 'date_creation')


# ---------- ADMIN CONTACT MESSAGE ----------

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ('nom', 'email', 'sujet', 'date_creation')
    search_fields = ('nom', 'email', 'sujet', 'message')
    list_filter = ('date_creation',)


# ---------- ADMIN DEVICE LANGUAGE ----------

@admin.register(DeviceLanguage)
class DeviceLanguageAdmin(admin.ModelAdmin):
    list_display = ('device_id', 'language', 'date_modif')
    search_fields = ('device_id',)
    list_filter = ('language',)


site_header = "JESUS SAUVE Admin"
site_title = "JESUS SAUVE"
index_title = "Gestion du contenu mobile"
