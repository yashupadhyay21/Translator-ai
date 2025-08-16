from deep_translator import GoogleTranslator

def translate_german_text_to_english(text, chunk_size=4500):
    translator = GoogleTranslator(source='de', target='en')
    translated_text = ""

    for i in range(0, len(text), chunk_size):
        chunk = text[i:i+chunk_size]
        try:
            translated_chunk = translator.translate(chunk)
            translated_text += translated_chunk + "\n"
        except Exception as e:
            print(f"❌ Error in chunk {i//chunk_size + 1}: {e}")
            translated_text += "[Translation Error]\n"

    return translated_text

if __name__ == "__main__":
    print("📋 Paste the German text from LinkedIn (press Enter twice to finish):")
    lines = []
    while True:
        line = input()
        if line.strip() == "":
            break
        lines.append(line)

    german_text = "\n".join(lines)
    english_text = translate_german_text_to_english(german_text)

    print("\n✅ Translated English Text:\n")
    print(english_text)
