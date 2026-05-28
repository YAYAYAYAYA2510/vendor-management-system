from django.db import models
from decimal import Decimal
import re

# def generate_custom_id(model_class,prefix,field_name):
#     last_obj = model_class.objects.order_by('-id').first()
#     if last_obj:
#         last_value = getattr(last_obj,field_name)
#         if last_value:
#             numbers = re.findall(r'\d+',str(last_value))
#             if numbers:
#                 num = int(numbers[-1])
#                 return (f"{prefix}"f"{num+1:03d}")
#     return f"{prefix}001"
import re

def generate_custom_id(model_class,prefix,field_name):
    last_obj = model_class.objects.order_by('-id').first()
    if last_obj:
        last_value = getattr(last_obj,field_name)
        numbers = re.findall(r'\d+',str(last_value))
        if numbers:
            num = int(numbers[-1]) + 1
        else:
            num = 1
    else:
        num = 1
    while True:
        new_id = f"{prefix}{num:03d}"
        exists = model_class.objects.filter(**{field_name: new_id}).exists()
        if not exists:
            return new_id
        num += 1

# Create your models here.
class Parts(models.Model):
    part_id=models.CharField(max_length=20,unique=True)
    part_name=models.CharField(max_length=100,default='spare')
    description=models.TextField(max_length=300)
    material_type=models.CharField(max_length=100)
    unit=models.CharField(max_length=50)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def save(self,*args,**kwargs):
        if not self.part_id:
             self.part_id=generate_custom_id(Parts,"PAR",'part_id')
        super().save(*args,**kwargs)
    def __str__(self):
        return self.part_id
    
class VendorStatus(models.Model):
    STATUS_CHOICES = [('NEW', 'New'),('TRIAL', 'Trial'),('APPROVED', 'Approved'),('HOLD', 'Hold'),('REJECTED', 'Rejected'),]
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,unique=True)
    def __str__(self):
        return self.status

class Vendor(models.Model):
    STATUS_CHOICES = [('NEW', 'New'),('TRIAL', 'Trial'),('APPROVED', 'Approved'),('HOLD', 'Hold'),('REJECTED', 'Rejected'),]    
    vendor_id=models.CharField(max_length=20,unique=True,default=000)
    owner_name=models.CharField(max_length=100,default="sample")
    company_name=models.CharField(max_length=50,default="sample.inc")
    email=models.EmailField(unique=True,default="sample@gmail.com")
    phone=models.CharField(max_length=20,default="")
    address=models.TextField(default="example")
    city=models.CharField(max_length=100,default="example")
    country=models.CharField(max_length=100)
    gst_number=models.CharField(max_length=50,unique=True)
    gst_percentage=models.DecimalField(max_digits=5,decimal_places=2)
    pan_number=models.CharField(max_length=20,blank=True,null=True)
    certificate_file=models.FileField(upload_to='vendor_certificates',blank=True,null=True)
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default='NEW')
    is_active=models.BooleanField(default=True)
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    def save(self,*args,**kwargs):
        if not self.vendor_id:
            self.vendor_id=generate_custom_id(Vendor,"VEN",'vendor_id')
        super().save(*args,**kwargs)
    def __str__(self):
        return self.company_name
    
class VendorPart(models.Model):
    vendor=models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name='vendor_parts')
    part=models.ForeignKey(Parts,on_delete=models.CASCADE,related_name='part_vendors')
    vendor_part_code=models.CharField(max_length=100,blank=True,null=True)
    unit_price=models.DecimalField(max_digits=10,decimal_places=2)
    gst_percentage=models.DecimalField(max_digits=5,decimal_places=2)
    minimum_order_quantitiy=models.PositiveIntegerField(default=1)
    lead_time_delays=models.PositiveIntegerField()
    production_capacity=models.PositiveIntegerField(blank=True,null=True)
    quality_score=models.DecimalField(max_digits=5,decimal_places=2,blank=True,null=True)
    is_active=models.BooleanField(default=True)
    last_price_updated=models.DateField(blank=True,null=True)
    price_valid_until=models.DateField(blank=True,null=True)
    created_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together=('vendor','part')
    def __str__(self):
        return f"{self.vendor.company_name}-{self.part.part_name}"
    
class VendorHistory(models.Model):
    vendor=models.OneToOneField(Vendor,on_delete=models.CASCADE,related_name='history')
    total_orders=models.PositiveIntegerField(default=0)
    successful_orders=models.PositiveIntegerField(default=0)
    rejected_orders=models.PositiveIntegerField(default=0)
    delayed_orders=models.PositiveIntegerField(default=0)
    fraud_cases=models.PositiveIntegerField(default=0)
    average_delivery_days=models.DecimalField(decimal_places=2,max_digits=5,blank=True,null=True)
    customer_satisfaction_score=models.DecimalField(max_digits=5,decimal_places=2,blank=True,null=True)
    remarks=models.TextField(blank=True,null=True)
    updated_at=models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"History-{self.vendor.company_name}"
    
class VendorAIRating(models.Model):
    vendor=models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name='ai_ratings')
    performance_rating=models.DecimalField(max_digits=5,decimal_places=2)
    price_rating=models.DecimalField(max_digits=5,decimal_places=2)
    quality_rating=models.DecimalField(max_digits=5,decimal_places=2)
    delivery_rating=models.DecimalField(max_digits=5,decimal_places=2)
    compilance_rating=models.DecimalField(max_digits=5,decimal_places=2)
    fraud_risk_rating=models.DecimalField(max_digits=5,decimal_places=2)
    overall_rating=models.DecimalField(max_digits=5,decimal_places=2)
    ai_remarks=models.TextField(blank=True,null=True)
    evaluated_at=models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.vendor.company_name}-{self.overall_rating}"
    
class RFQ(models.Model):
    STATUS_CHOICES = [('DRAFT', 'Draft'),('SENT', 'Sent'),('CLOSED', 'Closed'),('CANCELLED', 'Cancelled'),]
    rfq_number = models.CharField(max_length=100,unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True,null=True)
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default='DRAFT')
    created_at=models.DateTimeField(auto_now_add=True)
    required_date=models.DateField(blank=True,null=True)
    def __str__(self):
        return self.rfq_number
    
class RFQItem(models.Model):
    rfq=models.ForeignKey(RFQ,on_delete=models.CASCADE,related_name='items')
    part=models.ForeignKey(Parts,on_delete=models.CASCADE,related_name='rfq_items')
    quantity=models.PositiveIntegerField()
    remarks=models.TextField(blank=True,null=True)
    def __str__(self):
        return f"{self.rfq.rfq_number}-{self.part.part_name}"
    
class RFQVendor(models.Model):
    STATUS_CHOICES=[('SENT', 'Sent'),('RESPONDED', 'Responded'),('NO_RESPONSE', 'No Response'),('REJECTED', 'Rejected'),]
    rfq=models.ForeignKey(RFQ,on_delete=models.CASCADE,related_name='rfq_vendors')
    vendor=models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name='vendor_rfqs')
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default="SENT")
    sent_date=models.DateTimeField(auto_now_add=True)
    responded_date=models.DateTimeField(null=True,blank=True)
    class Meta:
        unique_together=('rfq','vendor')
    def __str__(self):
        return f"{self.rfq.rfq_number}-{self.vendor.company_name}"
    
class VendorQuotation(models.Model):
    STATUS_CHOICES = [('PENDING', 'Pending'),('ACCEPTED', 'Accepted'),('REJECTED', 'Rejected'),]
    rfq_vendor=models.ForeignKey(RFQVendor,on_delete=models.CASCADE,related_name='quotations')
    vendor=models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name='quotations',null=True,blank=True)
    quotation_number=models.CharField(max_length=100,unique=True)
    quotation_date=models.DateField()
    valid_until=models.DateField()
    total_amount=models.DecimalField(max_digits=12,decimal_places=2,default=0)
    delivery_terms=models.TextField(blank=True,null=True)
    document=models.FileField(upload_to='vendor_quotations/',blank=True,null=True)
    status=models.CharField(max_length=20,choices=STATUS_CHOICES,default='PENDING')
    created_at=models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        if not self.quotation_number:
            self.quotation_number = (generate_custom_id(VendorQuotation,"QUO","quotation_number"))
        super().save(*args, **kwargs)
    def __str__(self):
        return self.quotation_number

class VendorQuotationItem(models.Model):
    quotation=models.ForeignKey(VendorQuotation,on_delete=models.CASCADE,related_name='quotation_parts')
    part=models.ForeignKey(Parts,on_delete=models.CASCADE,related_name='quotation_parts')
    quantity=models.PositiveIntegerField()
    quoted_price=models.DecimalField(max_digits=10,decimal_places=2)
    gst_percentage=models.DecimalField(max_digits=5,decimal_places=2)
    lead_time_delays=models.PositiveIntegerField()
    subtotal=models.DecimalField(max_digits=12,decimal_places=2)
    def save(self, *args, **kwargs):
        base_amount = (self.quantity *self.quoted_price)
        gst_amount = (Decimal( base_amount) * Decimal(self.gst_percentage)) / 100
        self.subtotal = (Decimal(base_amount) + gst_amount)
        super().save(*args, **kwargs)
        total = sum(item.subtotal for item in self.quotation.quotation_parts.all())
        self.quotation.total_amount = total
        self.quotation.save()
    def __str__(self):
        return f"{self.quotation.quotation_number}-{self.part.part_name}"
    
class BPO(models.Model):
    STATUS_CHOICES = [('PENDING', 'Pending'),('MATCHED', 'Matched'),('MISMATCH', 'Mismatch'),]
    quotation=models.OneToOneField(VendorQuotation,on_delete=models.CASCADE,related_name='bpo')
    bpo_number=models.CharField(max_length=100,unique=True)
    bpo_date=models.DateField()
    document=models.FileField(upload_to='bpo_documents/',blank=True,null=True)
    ai_match_score = models.DecimalField(max_digits=5,decimal_places=2,blank=True,null=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='PENDING')
    remarks = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.bpo_number
    
class AIComparisonResult(models.Model):
    rfq = models.ForeignKey(RFQ,on_delete=models.CASCADE,related_name='ai_results')
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name='ai_comparisons')
    quotation_match_score = models.DecimalField(max_digits=5,decimal_places=2)
    price_score = models.DecimalField(max_digits=5,decimal_places=2)
    quality_score = models.DecimalField(max_digits=5,decimal_places=2)
    delivery_score = models.DecimalField(max_digits=5,decimal_places=2)
    risk_score = models.DecimalField(max_digits=5,decimal_places=2)
    overall_score = models.DecimalField(max_digits=5,decimal_places=2)
    recommended = models.BooleanField(default=False)
    ai_reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    confidence_score=models.DecimalField(max_digits=5,decimal_places=2,default=0)
    def __str__(self):
        return f"{self.vendor.company_name} - {self.overall_score}"

class PurchaseOrder(models.Model):
    STATUS_CHOICES = [('CREATED', 'Created'),('SENT', 'Sent'),('CONFIRMED', 'Confirmed'),('RECEIVED', 'Received'),('CANCELLED', 'Cancelled'),]
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name='purchase_orders')
    rfq = models.ForeignKey(RFQ,on_delete=models.SET_NULL,null=True,blank=True)
    po_number = models.CharField(max_length=100,unique=True)
    po_date = models.DateField()
    total_amount = models.DecimalField(max_digits=12,decimal_places=2)
    ai_generated = models.BooleanField(default=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='CREATED')
    remarks = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.po_number
    
class PurchaseOrderItem(models.Model):
    purchase_order = models.ForeignKey(PurchaseOrder,on_delete=models.CASCADE,related_name='po_items')
    part = models.ForeignKey(Parts,on_delete=models.CASCADE)
    quotation_item = models.ForeignKey(VendorQuotationItem,on_delete=models.SET_NULL,null=True,blank=True)
    quantity = models.PositiveIntegerField()
    unit_price = models.DecimalField(max_digits=10,decimal_places=2)
    gst_percentage = models.DecimalField(max_digits=5,decimal_places=2,default=0)
    subtotal = models.DecimalField(max_digits=12,decimal_places=2)
    def save(self, *args, **kwargs):
        base_amount = (Decimal(str(self.quantity))*Decimal(str(self.unit_price)))
        gst_amount = (base_amount *Decimal(str(self.gst_percentage))) / Decimal("100")
        self.subtotal = base_amount + gst_amount
        super().save(*args, **kwargs)
        total = sum(item.subtotal for item in self.purchase_order.po_items.all())
        self.purchase_order.total_amount = total
        self.purchase_order.save()
    def __str__(self):
        return f"{self.purchase_order.po_number} - {self.part.part_name}"
    
class Invoice(models.Model):
    STATUS_CHOICES = [('PENDING', 'Pending'),('VERIFIED', 'Verified'),('REJECTED', 'Rejected'),]
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE,related_name='invoices')
    purchase_order = models.ForeignKey(PurchaseOrder,on_delete=models.CASCADE,related_name='invoices')
    invoice_number = models.CharField(max_length=100,unique=True)
    invoice_date = models.DateField()
    total_amount = models.DecimalField(max_digits=12,decimal_places=2)
    gst_amount = models.DecimalField(max_digits=12,decimal_places=2)
    invoice_document = models.FileField(upload_to='invoice_documents/',blank=True,null=True)
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='PENDING')
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.invoice_number
    
class InvoiceItem(models.Model):
    invoice=models.ForeignKey(Invoice,on_delete=models.CASCADE)
    part=models.ForeignKey(Parts,on_delete=models.CASCADE)
    quantity=models.PositiveIntegerField()
    unit_price=models.DecimalField(max_digits=10,decimal_places=2)
    gst_percentage = models.DecimalField(max_digits=5,decimal_places=2,default=18)
    subtotal = models.DecimalField(max_digits=12,decimal_places=2,default=0)
    def save(self, *args, **kwargs):
        base_amount = (self.quantity *self.unit_price)
        gst_amount = (base_amount *self.gst_percentage) / 100
        self.subtotal = (base_amount + gst_amount)
        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.invoice.invoice_number}-{self.part.part_id}"

class GoodsReceipt(models.Model):
    STATUS_CHOICES = [('RECEIVED', 'Received'),('PARTIAL', 'Partial'),('NOT_RECEIVED', 'Not Received'),]
    purchase_order = models.ForeignKey(PurchaseOrder,on_delete=models.CASCADE,related_name='goods_receipts')
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE)
    received_date = models.DateField()
    received_status = models.CharField(max_length=20,choices=STATUS_CHOICES)
    inspection_status = models.BooleanField(default=False)
    quality_check_status = models.BooleanField(default=False)
    remarks = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"GRN - {self.purchase_order.po_number}"

class GoodsReceiptItem(models.Model):
    goods_receipt = models.ForeignKey(GoodsReceipt,on_delete=models.CASCADE)
    part = models.ForeignKey(Parts,on_delete=models.CASCADE)
    ordered_quantity = models.PositiveIntegerField()
    received_quantity = models.PositiveIntegerField()
    rejected_quantity = models.PositiveIntegerField(default=0)
    accepted_quantity = models.PositiveIntegerField(default=0)
    def __str__(self):
        return f"{self.goods_receipt.purchase_order.po_number}-{self.part.part_id}"

class FraudAnalysis(models.Model):
    invoice = models.ForeignKey(Invoice,on_delete=models.CASCADE,related_name='fraud_analysis')
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE)
    fraud_score = models.DecimalField(max_digits=5,decimal_places=2)
    duplicate_invoice_flag = models.BooleanField(default=False)
    price_mismatch_flag = models.BooleanField(default=False)
    quantity_mismatch_flag = models.BooleanField(default=False)
    delivery_mismatch_flag = models.BooleanField(default=False)
    ai_remarks = models.TextField(blank=True,null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"{self.vendor.company_name} - {self.fraud_score}"

class AuditLog(models.Model):
    ACTION_CHOICES = [('CREATE', 'Create'),('UPDATE', 'Update'),('DELETE', 'Delete'),('APPROVE', 'Approve'),('REJECT', 'Reject'),]
    module_name = models.CharField(max_length=100)
    record_id = models.PositiveIntegerField()
    action = models.CharField(max_length=20,choices=ACTION_CHOICES)
    old_value = models.JSONField(blank=True,null=True)
    new_value = models.JSONField(blank=True,null=True)
    changed_by = models.CharField(max_length=255)
    changed_at = models.DateTimeField(auto_now_add=True)
    remarks = models.TextField(blank=True,null=True)
    def __str__(self):
        return f"{self.module_name} - {self.action}"
    
class VendorPerformanceLog(models.Model):
    vendor=models.ForeignKey(Vendor,on_delete=models.CASCADE)
    month=models.DateField()
    delivery_score=models.DecimalField(max_digits=5,decimal_places=2)
    quality_score=models.DecimalField(max_digits=5,decimal_places=2)
    price_score=models.DecimalField(max_digits=5,decimal_places=2)
    overall_score=models.DecimalField(max_digits=5,decimal_places=2)
    def __str__(self):
        return f"{self.vendor.company_name}-{self.overall_score}"
    
class BOM(models.Model):
    bom_id= models.CharField(max_length=100,unique=True)
    product_name = models.CharField(max_length=255)
    description = models.TextField(blank=True,null=True)
    revision_number = models.CharField(max_length=20,default='R1')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def save(self, *args, **kwargs):
        if not self.bom_id:
            self.bom_id = generate_custom_id(BOM,"BOM","bom_id")
        super().save(*args, **kwargs)
    def __str__(self):
        return (f"{self.bom_id}"f" - {self.product_name}")
    
class BOMItem(models.Model):
    bom = models.ForeignKey(BOM,on_delete=models.CASCADE,related_name='bom_items')
    part = models.ForeignKey(Parts,on_delete=models.CASCADE,related_name='bom_components')
    quantity = models.DecimalField(max_digits=10,decimal_places=2)
    unit = models.CharField(max_length=50)
    wastage_percentage = models.DecimalField(max_digits=5,decimal_places=2,default=0)
    remarks = models.TextField(blank=True,null=True)
    def __str__(self):
        return (f"{self.bom.product_name}"f" - {self.part.part_name}")
    
class EmailLog(models.Model):
    vendor = models.ForeignKey(Vendor,on_delete=models.CASCADE)
    rfq = models.ForeignKey(RFQ,on_delete=models.CASCADE)
    subject = models.CharField(max_length=255)
    sent_status = models.BooleanField(default=False)
    sent_at = models.DateTimeField(auto_now_add=True)
    remarks = models.TextField(blank=True,null=True)