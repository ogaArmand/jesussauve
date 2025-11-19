# utils/deepl_translate.py
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

try:
    # usage correct du package deepl
    from deepl import Translator
except Exception:
    Translator = None

class DeepLTranslator:
    def __init__(self, auth_key=None):
        self.auth_key = auth_key or getattr(settings, "DEEPL_API_KEY", None)
        logger.debug("DeepL key present: %s", bool(self.auth_key))
        if not self.auth_key:
            logger.warning("DEEPL_API_KEY not set in settings; translations disabled.")
        if Translator and self.auth_key:
            self.client = Translator(self.auth_key)
        else:
            self.client = None

    def translate(self, text, target_lang="EN-US"):
        if not text:
            return text
        if not self.client:
            logger.debug("DeepL client not available; returning original text.")
            return text
        try:
            res = self.client.translate_text(text, target_lang=target_lang)
      
            # res may be a TextResult
            logger.debug("DeepL result: detected=%s text=%s",
                         getattr(res, "detected_source_lang", None),
                         (res.text if hasattr(res, "text") else str(res)))
            return res.text if hasattr(res, "text") else str(res)
        except Exception as e:
            logger.exception("DeepL translate error: %s", e)
            return text

    def translate_bulk(self, texts, target_lang="EN-US"):
        if not texts:
            return texts
        if not self.client:
            return texts
        try:
            results = self.client.translate_text(texts, target_lang=target_lang)
            # results is a list of TextResult
            if isinstance(results, (list, tuple)):
                return [r.text for r in results]
            return [results.text]
        except Exception as e:
            logger.exception("DeepL bulk translate error: %s", e)
            return texts
