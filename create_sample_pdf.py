from fpdf import FPDF

# Install if not already: pip install fpdf

def create_german_pdf(filename):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    german_text = """Dies ist ein Beispieltext in deutscher Sprache.
    Wir möchten diesen Text automatisch ins Englische übersetzen.
    Dieses Tool wird sehr nützlich für Übersetzungen sein."""

    pdf.multi_cell(0, 10, german_text)
    pdf.output(filename)
    print(f"✅ Created sample PDF: {filename}")

if __name__ == "__main__":
    create_german_pdf("german_sample.pdf")
