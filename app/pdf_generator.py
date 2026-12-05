from io import BytesIO
from hashlib import sha256

import qrcode

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import ImageReader


def generate_certificate_pdf(metadata, verification_url):
    buffer = BytesIO()

    width, height = landscape(A4)

    pdf = canvas.Canvas(
        buffer,
        pagesize=(width, height),
    )

    pdf.setTitle("FIEK Verify - Certificate")
    pdf.setAuthor(metadata["issuer"])
    pdf.setSubject("Demonstration workshop certificate")

    navy = HexColor("#142B46")
    gold = HexColor("#BCA36A")
    muted = HexColor("#64748B")
    background = HexColor("#FFFDF8")

    pdf.setFillColor(background)
    pdf.rect(
        0, 0, width, height,
        fill=1, stroke=0,
    )

    pdf.setStrokeColor(navy)
    pdf.setLineWidth(3)
    pdf.rect(
        18, 18,
        width - 36, height - 36,
    )

    pdf.setStrokeColor(gold)
    pdf.setLineWidth(1)
    pdf.rect(
        28, 28,
        width - 56, height - 56,
    )

    def centered(text, y, font, size, color,
                 max_width=None):

        pdf.setFillColor(color)

        if max_width is None:
            max_width = width - 100

        while (
            pdf.stringWidth(text, font, size)
            > max_width
            and size > 8
        ):
            size -= 1

        pdf.setFont(font, size)
        pdf.drawCentredString(width / 2, y, text)

    centered(
        "FIEK VERIFY",
        height - 83,
        "Helvetica-Bold", 24, navy,
    )

    centered(
        "BLOCKJUMP KOSOVO 2026",
        height - 110,
        "Helvetica", 12, gold,
    )

    centered(
        "Certificate of Participation",
        height - 175,
        "Times-Bold", 38, navy,
    )

    centered(
        "This certificate is presented to",
        height - 216,
        "Helvetica", 15, muted,
    )

    centered(
        metadata["participant_name"],
        height - 270,
        "Times-Bold", 42, navy,
    )

    pdf.setStrokeColor(gold)
    pdf.line(
        150, height - 288,
        width - 150, height - 288,
    )

    centered(
        "For participating in",
        height - 325,
        "Helvetica", 14, muted,
    )

    centered(
        metadata["event"],
        height - 357,
        "Helvetica-Bold", 23, navy,
    )

    centered(
        f"Issued on: {metadata['issued_on']}",
        height - 395,
        "Helvetica", 14, muted,
    )

    pdf.setStrokeColor(navy)
    pdf.line(65, 112, 320, 112)

    pdf.setFillColor(navy)
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawCentredString(
        192, 95, metadata["issuer"]
    )

    qr = qrcode.QRCode(
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=8,
        border=4,
    )

    qr.add_data(verification_url)
    qr.make(fit=True)

    qr_image = qr.make_image(
        fill_color="black",
        back_color="white",
    ).convert("RGB")

    pdf.drawImage(
        ImageReader(qr_image),
        width - 160,
        75,
        width=105,
        height=105,
    )

    pdf.setFont("Helvetica", 10)
    pdf.drawCentredString(
        width - 107,
        62,
        "Scan to verify",
    )

    centered(
        "DEMONSTRATION CERTIFICATE",
        59,
        "Helvetica-Bold", 10, muted,
    )

    centered(
        metadata["public_id"],
        44,
        "Helvetica", 8, muted,
    )

    pdf.showPage()
    pdf.save()

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes


def calculate_pdf_sha256(pdf_bytes):
    return sha256(pdf_bytes).hexdigest()
