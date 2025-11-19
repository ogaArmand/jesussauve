from django.db import models
from django.contrib.auth import get_user_model
from .current_user import get_current_user  # middleware attendu
from app.utils.model_mixins import TranslatableModelMixin

User = get_user_model()


class TimeStampedModel(models.Model):
    date_creation = models.DateTimeField(auto_now_add=True, editable=False)
    date_modif = models.DateTimeField(auto_now=True, editable=False)
    created_by = models.ForeignKey(
        User, related_name="%(class)s_created", null=True, blank=True,
        on_delete=models.SET_NULL, editable=False
    )
    updated_by = models.ForeignKey(
        User, related_name="%(class)s_updated", null=True, blank=True,
        on_delete=models.SET_NULL, editable=False
    )

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        user = get_current_user()
        if not self.pk and not self.created_by and user and getattr(user, "is_authenticated", False):
            self.created_by = user
        if user and getattr(user, "is_authenticated", False):
            self.updated_by = user
        super().save(*args, **kwargs)


class ContentItem(TranslatableModelMixin, TimeStampedModel):
    TYPE_MESSAGE = 'message'
    TYPE_MIRACLE = 'miracle'
    TYPE_BONUS = 'bonus'
    TYPE_CHOICES = [
        (TYPE_MESSAGE, 'Message'),
        (TYPE_MIRACLE, 'Miracle'),
        (TYPE_BONUS, 'Bonus'),
    ]

    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    libelle = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    libelle_deepl = models.CharField(max_length=255, blank=True, null=True)
    description_deepl = models.TextField(blank=True, null=True)
    couleur = models.CharField(max_length=20, blank=True)
    image = models.ImageField(upload_to='content_images/', blank=True, null=True)

    TRANSLATABLE_FIELDS = {
        "libelle": ("libelle_deepl", "EN-US"),
        "description": ("description_deepl", "EN-US"),
    }

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return self.type


class ContentItemDetail(TranslatableModelMixin, TimeStampedModel):
    contentitem = models.ForeignKey(ContentItem, related_name='details', on_delete=models.CASCADE)
    theme = models.CharField(max_length=255, verbose_name="Thème")
    themereduit = models.CharField(max_length=255, verbose_name="Thème reduit", null=True)
    these = models.CharField(max_length=255, verbose_name="Thèse", null=True)
    antithese = models.CharField(max_length=255, verbose_name="Antithèse", null=True)
    nombre_verset = models.CharField(max_length=255, verbose_name="Nombre de versets")
    description = models.CharField(max_length=255, verbose_name="Commentaire")
    theme_deepl = models.CharField(max_length=255, blank=True, null=True)
    themereduit_deepl = models.CharField(max_length=255, blank=True, null=True)
    these_deepl = models.CharField(max_length=255, blank=True, null=True)
    antithese_deepl = models.CharField(max_length=255, blank=True, null=True)
    nombre_verset_deepl = models.CharField(max_length=255, blank=True, null=True)
    description_deepl = models.CharField(max_length=255, blank=True, null=True)
    couleur = models.CharField(max_length=20, blank=True)
    image = models.ImageField(upload_to='content_images/', blank=True, null=True)
    icone = models.ImageField(upload_to='content_images/', blank=True, null=True)

    TRANSLATABLE_FIELDS = {
        "theme": ("theme_deepl", "EN-US"),
        "themereduit": ("themereduit_deepl", "EN-US"),
        "these": ("these_deepl", "EN-US"),
        "antithese": ("antithese_deepl", "EN-US"),
        "nombre_verset": ("nombre_verset_deepl", "EN-US"),
        "description": ("description_deepl", "EN-US"),
    }

    class Meta:
        ordering = ['-date_creation']
        verbose_name = "Détail de contenu"
        verbose_name_plural = "Détails de contenu"

    def __str__(self):
        return f"{self.contentitem.type} - {self.theme[:40]}"


class VersetBiblique(TranslatableModelMixin, TimeStampedModel):
    content_detail = models.ForeignKey(ContentItemDetail, related_name='versets', on_delete=models.CASCADE)
    titre = models.CharField(max_length=255, verbose_name="Titre")
    commentaire = models.TextField(verbose_name="Commentaire")
    passage = models.TextField(verbose_name="Passage")
    reference = models.CharField(max_length=255, blank=True)
    titre_deepl = models.CharField(max_length=255, blank=True, null=True)
    commentaire_deepl = models.TextField(blank=True, null=True)
    passage_deepl = models.TextField(blank=True, null=True)
    reference_deepl = models.CharField(max_length=255, blank=True, null=True)
    couleur = models.CharField(max_length=20, blank=True)
    estthese = models.BooleanField(default=True, verbose_name="est dans la thèse")
    ordre = models.IntegerField(default=0)

    TRANSLATABLE_FIELDS = {
        "titre": ("titre_deepl", "EN-US"),
        "commentaire": ("commentaire_deepl", "EN-US"),
        "passage": ("passage_deepl", "EN-US"),
        "reference": ("reference_deepl", "EN-US"),
    }

    class Meta:
        ordering = ['-date_creation']
        verbose_name = "Verset biblique"
        verbose_name_plural = "Versets bibliques"

    def __str__(self):
        return f"{self.titre} — {self.passage}"


class Conversion(TimeStampedModel):
    nom = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    telephone = models.CharField(max_length=30, blank=True)
    ville = models.CharField(max_length=100, blank=True)
    message = models.TextField(blank=True)
    language = models.CharField(max_length=10, default='fr')

    def __str__(self):
        return f"Conversion: {self.nom} ({self.date_creation.date()})"


class ContactMessage(TimeStampedModel):
    nom = models.CharField(max_length=150)
    email = models.EmailField(blank=True)
    sujet = models.CharField(max_length=255, blank=True)
    message = models.TextField()

    def __str__(self):
        return f"Contact: {self.nom} - {self.sujet}"


class DeviceLanguage(TimeStampedModel):
    device_id = models.CharField(max_length=255, unique=True)
    language = models.CharField(max_length=10, default='fr')

    def __str__(self):
        return f"{self.device_id} -> {self.language}"
