# from reportlab.pdfgen import canvas

# def generate_rfq_pdf(rfq):
#     filename = f"media/rfq_{rfq.rfq_number}.pdf"
#     c = canvas.Canvas(filename)
#     c.drawString(100,800,f"RFQ Number: {rfq.rfq_number}")
#     y = 760
#     for item in rfq.items.all():
#         c.drawString(100,y,f"{item.part.part_name} - Qty: {item.quantity}")
#         y -= 20
#     c.save()
#     return filename