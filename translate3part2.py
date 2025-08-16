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
    # reduce fontsize until text width fits max_width (or hit min size)
    fontsize = start_size
    # fitz.get_text_length(text, fontname, fontsize) returns width in points
    while fontsize > 4 and fitz.get_text_length(text, fontname, fontsize) > max_width:
        fontsize -= 0.5
    return max(fontsize, 4)

def translate_pdf_first_3_pages(input_path, output_path):
    doc = fitz.open(input_path)

    total_pages = min(3, len(doc))  # only first 3 pages

    for page_num in range(total_pages):
        page = doc[page_num]
        blocks = page.get_text("dict")["blocks"]

        for block in blocks:
            if "lines" not in block:
                continue
            for line in block["lines"]:
                for span in line["spans"]:
                    original_text = span["text"].strip()
                    if not original_text:
                        continue

                    translated_text = translate_text(original_text)
                    if not translated_text:
                        translated_text = "[Translation Empty]"
                    # original bbox and small expansion for safety
                    rect = fitz.Rect(span["bbox"])
                    # expand width/height to allow wrapping / longer text
                    expand_w = max(20, rect.width * 0.5)  # add some width
                    expand_h = max(rect.height * 2, span["size"] * 2)  # allow more lines
                    target_rect = fitz.Rect(rect.x0, rect.y0, rect.x1 + expand_w, rect.y0 + expand_h)

                    # White out the original text area (slightly bigger to avoid artifacts)
                    wipe_rect = fitz.Rect(rect.x0 - 1, rect.y0 - 1, rect.x1 + 1, rect.y1 + 1)
                    page.draw_rect(wipe_rect, color=(1, 1, 1), fill=(1, 1, 1))

                    # choose fallback font
                    font_choice = "helv"
                    if "Times" in span.get("font", ""):
                        font_choice = "times"
                    elif "Courier" in span.get("font", ""):
                        font_choice = "cour"

                    # compute fontsize that fits width
                    start_size = span.get("size", 11)
                    # since we expanded the width, use that width to fit
                    max_width = target_rect.width - 2  # small padding
                    fontsize = fit_fontsize_for_width(translated_text, font_choice, max_width, start_size)

                    # Insert translated text with left alignment (0). It will wrap inside target_rect.
                    # If you want center or right align, change align parameter: 1=center, 2=right
                    page.insert_textbox(
                        target_rect,
                        translated_text,
                        fontname=font_choice,
                        fontsize=fontsize,
                        color=(0, 0, 0),
                        align=0,  # left align, will wrap
                    )

        print(f"✅ Page {page_num + 1} translated")

    doc.save(output_path)
    print(f"\n📄 Preview PDF (3 pages) saved to: {output_path}")

# ======================
# 🔁 MAIN EXECUTION
# ======================
if __name__ == "__main__":
    input_pdf = "a2_skript_gr.pdf"
    output_pdf = "a2_skript_en_preview.pdf"
    print("🔍 Translating first 3 pages... Please wait.")
    translate_pdf_first_3_pages(input_pdf, output_pdf)
