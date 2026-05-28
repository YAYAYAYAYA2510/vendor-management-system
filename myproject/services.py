from decimal import Decimal
from datetime import date
import pandas as pd
from django.db import transaction
from myapp.models import BOM,generate_custom_id

def create_invoice_from_po(po):
    invoice = Invoice.objects.create(vendor=po.vendor,purchase_order=po,invoice_number=generate_custom_id(Invoice,"INV","invoice_number"),invoice_date=date.today(),total_amount=po.total_amount,gst_amount=Decimal("0"),status="PENDING")
    gst_total = Decimal("0")
    for item in po.po_items.all():
        if item.quotation_item:
            gst_percent = (item.quotation_item.gst_percentage)
        else:
            gst_percent = Decimal("18")
        base = (Decimal(str(item.quantity))*Decimal(str(item.unit_price)))
        gst = (base *Decimal(str(gst_percent))) / Decimal("100")
        gst_total += gst
    invoice.gst_amount = gst_total
    invoice.save()
    return invoice

def complete_procurement_cycle(po):
    invoice = create_invoice_from_po(po)
    goods_receipt = GoodsReceipt.objects.create(purchase_order=po,vendor=po.vendor,received_date=date.today(),received_status="RECEIVED",inspection_status=True,quality_check_status=True,remarks="Auto-generated receipt")
    run_fraud_analysis(invoice)
    update_vendor_history(po.vendor)
    update_vendor_ai_rating(po.vendor)
    return {"invoice": invoice,"goods_receipt": goods_receipt,}

# def complete_procurement_cycle(best_vendor_result):
#     po = create_po_from_ai(best_vendor_result)
#     invoice = create_invoice_from_po(po)
#     return {'po': po,'invoice': invoice,}

# def complete_receiving_cycle(invoice):
#     run_fraud_analysis(invoice)
#     update_vendor_history(invoice.vendor)
#     update_vendor_ai_rating(invoice.vendor)

from django.core.mail import send_mail

def send_rfq_email(vendor, rfq):
    subject = f"RFQ {rfq.rfq_number}"
    message = f"""
        Dear {vendor.company_name},
        You are invited to submit quotation for:
        {rfq.title}
        Regards,
        Procurement Team
        """
    send_mail(subject,message,'your_email@gmail.com',[vendor.email],fail_silently=False,)
    rfq_vendor.status="SENT"

def send_po_email(po):
    subject = f"Purchase Order {po.po_number}"
    message = f"""Dear {po.vendor.company_name},
        Purchase order has been generated.
        PO Number:{po.po_number}
        Total:
        {po.total_amount}
        Regards,
        Procurement Team
        """
    send_mail(subject,message,'your_email@gmail.com',[po.vendor.email],fail_silently=False,)
