import logging
from django.db import models
from .deepl_translate import DeepLTranslator

logger = logging.getLogger(__name__)

class TranslatableModelMixin(models.Model):
    class Meta:
        abstract = True

    _translator = DeepLTranslator()

    def translate_fields(self, force=False):
        mapping = getattr(self, "TRANSLATABLE_FIELDS", {})
        if not mapping:
            return

        for src_field, target in mapping.items():
            if isinstance(target, (list, tuple)):
                target_field = target[0]
                target_lang = target[1] if len(target) > 1 else "EN-US"
            else:
                target_field = target
                target_lang = "EN-US"

            # existence
            if not hasattr(self, src_field) or not hasattr(self, target_field):
                logger.warning("Invalid mapping %s -> %s on %s", src_field, target_field, self.__class__.__name__)
                continue

            src_value = getattr(self, src_field, None)
            dst_value = getattr(self, target_field, None)

            logger.debug("Translating: model=%s pk=%s field=%s target=%s src_value=%r dst_before=%r",
                         self.__class__.__name__, getattr(self, "pk", None), src_field, target_lang, src_value, dst_value)

            if not src_value:
                logger.debug("Skip %s because empty source", src_field)
                continue

            if dst_value and not force:
                logger.debug("Skip %s because target already populated", target_field)
                continue

            translated = self._translator.translate(str(src_value), target_lang=target_lang)
            logger.debug("Translated result for %s -> %s : %r", src_field, target_field, translated)

            # defensive: si la traduction est identique à la source, on ajoute info (pour debug)
            if str(translated).strip() == str(src_value).strip():
                logger.info("Translated text identical to source for %s.%s (possible no-op)", self.__class__.__name__, src_field)

            setattr(self, target_field, translated)

    def save(self, *args, **kwargs):
        # allow forcing
        force = kwargs.pop("force_translate", False)
        try:
            self.translate_fields(force=force)
        except Exception:
            logger.exception("Error during automatic translation")
        super().save(*args, **kwargs)
