from django.contrib import admin
from.models import Parts,Vendor,VendorPart,RFQ,RFQItem,VendorQuotation,VendorQuotationItem,BPO,Invoice,GoodsReceipt,VendorStatus,VendorHistory,VendorAIRating,RFQVendor,AIComparisonResult,PurchaseOrder,PurchaseOrderItem,FraudAnalysis,AuditLog


# Register your models here.
admin.site.register(Parts)
admin.site.register(Vendor)
admin.site.register(VendorPart)
admin.site.register(RFQ)
admin.site.register(RFQItem)
admin.site.register(VendorQuotation)
admin.site.register(VendorQuotationItem)
admin.site.register(BPO)
admin.site.register(Invoice)
admin.site.register(GoodsReceipt)
admin.site.register(VendorStatus)
admin.site.register(VendorHistory)
admin.site.register(VendorAIRating)
admin.site.register(RFQVendor)
admin.site.register(AIComparisonResult)
admin.site.register(PurchaseOrder)
admin.site.register(PurchaseOrderItem)
admin.site.register(FraudAnalysis)
admin.site.register(AuditLog)