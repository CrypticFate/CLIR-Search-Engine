from langdetect import detect, LangDetectException
from deep_translator import GoogleTranslator

def detect_language(text):
    """
    Detects language of the text.
    Returns 'bn', 'en', or 'unknown'.
    """
    try:
        lang = detect(text)
        if lang == 'bn':
            return 'bn'
        # Group others as 'en' or specific?
        # For this project, we primarily care if it is Bangla or not.
        return lang
    except LangDetectException:
        return 'unknown'

def translate_query(text, target_lang='en'):
    """
    Translates text to target_lang.
    """
    try:
        # deep_translator uses language codes like 'en', 'bn'
        translator = GoogleTranslator(source='auto', target=target_lang)
        translation = translator.translate(text)
        return translation
    except Exception as e:
        print(f"Translation Error: {e}")
        return text

def get_bilingual_query(text):
    """
    Returns a combined string with both English and Bangla versions.
    """
    lang = detect_language(text)
    if lang == 'bn':
        translated = translate_query(text, target_lang='en')
        return f"{text} {translated}"
    else:
        # Assume EN (or other), translate to BN
        translated = translate_query(text, target_lang='bn')
        return f"{text} {translated}"

if __name__ == "__main__":
    # Test
    q_bn = "চালের দাম"
    q_en = "Rice price"
    
    print(f"Query: {q_bn}, Lang: {detect_language(q_bn)}")
    print(f"Translated: {translate_query(q_bn, 'en')}")
    
    print(f"Query: {q_en}, Lang: {detect_language(q_en)}")
    print(f"Translated: {translate_query(q_en, 'bn')}")
