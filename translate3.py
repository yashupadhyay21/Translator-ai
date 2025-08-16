import fitz  # PyMuPDF
from deep_translator import GoogleTranslator

def translate_text(text, src='de', dest='en'):
    try:
        
        translator = GoogleTranslator(source=src, target=dest)
        return translator.translate(text)
    except Exception as e:
        print(f"❌ Error translating text: {e}")
        return "[Translation Error]"

def fit_fontsize_for_width(text, fontname, max_width, start_size):
    """
    Reduce fontsize until text width fits max_width (or hit min size).
    Uses fitz.get_text_length which returns width in points.
    """
    fontsize = start_size if start_size and start_size > 0 else 11
    # guard: if single word very long, we still reduce until reasonable minimum
    while fontsize > 4 and fitz.get_text_length(text, fontname, fontsize) > max_width:
        fontsize -= 0.5
    return max(fontsize, 4)

def translate_pdf_preserving_format(input_path, output_path, src_lang='de', dest_lang='en'):
    doc = fitz.open(input_path)
    translator = GoogleTranslator(source=src_lang, target=dest_lang)

    for page_num in range(len(doc)):
        page = doc[page_num]
        blocks = page.get_text("dict")["blocks"]

        for block in blocks:
            if "lines" not in block:
                continue
            for line in block["lines"]:
                for span in line["spans"]:
                    original_text = span.get("text", "").strip()
                    if not original_text:
                        continue

                    # Translate
                    translated_text = translate_text(original_text, src=src_lang, dest=dest_lang)
                    if not translated_text:
                        translated_text = "[Translation Empty]"

                    # Original bbox and a safer expanded rect for wrapping
                    rect = fitz.Rect(span["bbox"])
                    # Add some slack so translations that are longer can wrap
                    expand_w = max(20, rect.width * 0.5)   # widen by at least 20 points
                    expand_h = max(rect.height * 2, span.get("size", 11) * 2)  # allow multi-line
                    target_rect = fitz.Rect(rect.x0, rect.y0, rect.x1 + expand_w, rect.y0 + expand_h)

                    # White out the original text area (slightly larger to avoid artifacts)
                    wipe_rect = fitz.Rect(rect.x0 - 1, rect.y0 - 1, rect.x1 + 1, rect.y1 + 1)
                    page.draw_rect(wipe_rect, color=(1, 1, 1), fill=(1, 1, 1))

                    # Fallback font selection (PyMuPDF built-ins)
                    font_choice = "helv"
                    src_font = span.get("font", "")
                    if "Times" in src_font:
                        font_choice = "times"
                    elif "Courier" in src_font:
                        font_choice = "cour"

                    # Compute fontsize that fits the (expanded) width
                    start_size = span.get("size", 11)
                    max_width = max(1, target_rect.width - 2)  # small padding
                    fontsize = fit_fontsize_for_width(translated_text, font_choice, max_width, start_size)

                    # Insert translated text left-aligned (wraps inside target_rect)
                    # align: 0=left, 1=center, 2=right
                    page.insert_textbox(
                        target_rect,
                        translated_text,
                        fontname=font_choice,
                        fontsize=fontsize,
                        color=(0, 0, 0),
                        align=0,
                    )

        print(f"✅ Page {page_num + 1} translated")

    # Save new PDF with all pages modified
    doc.save(output_path)
    print(f"\n📄 Translated PDF saved to: {output_path}")

# ======================
# 🔁 MAIN EXECUTION
# ======================
if __name__ == "__main__":
    input_pdf = "a2_skript_gr.pdf"                # Input German PDF
    output_pdf = "a2_skript_en_translated.pdf"    # Output translated PDF
    print("🔍 Translating entire PDF... Please wait.")
    translate_pdf_preserving_format(input_pdf, output_pdf)
