import fitz 
from deep_translator import GoogleTranslator

def extract_text_from_pdf(file_path):
    doc = fitz.open(file_path)
    full_text = ""
    for page in doc:
        full_text += page.get_text()
    return full_text

def translate_text(text, src='de', dest='en', chunk_size=4500):
    translator = GoogleTranslator(source=src, target=dest)
    translated_text = ""

    for i in range(0, len(text), chunk_size):
        chunk = text[i:i+chunk_size]
        try:
            translated_chunk = translator.translate(chunk)
            translated_text += translated_chunk + "\n"
        except Exception as e:
            print(f"❌ Error translating chunk {i//chunk_size + 1}: {e}")
            translated_text += "[Translation Error]\n"

    return translated_text

def main():
    pdf_path = 'a2_skript_gr.pdf' 
    print("🔍 Extracting text from PDF...")
    german_text = extract_text_from_pdf(pdf_path)

    print("\n🌐 Translating to English...")
    english_text = translate_text(german_text)

    print("\n✅ Translated Text:\n")
    print(english_text)

    with open("translated_output.txt", "w", encoding="utf-8") as f:
        f.write(english_text)

if __name__ == "__main__":
    main()
