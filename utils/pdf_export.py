from fpdf import FPDF

def create_pdf(text, filename="notes.pdf"):

    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", size=12)

    # Clean unsupported characters
    text = text.encode("latin-1", "replace").decode("latin-1")

    lines = text.split("\n")

    for line in lines:

        line = line.strip()

        if line == "":
            pdf.ln(5)
        else:
            pdf.multi_cell(190, 8, line)

    pdf.output(filename)

    return filename