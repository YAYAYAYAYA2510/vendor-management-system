from django import forms
from .models import *


class PartForm(forms.ModelForm):
    class Meta:
        model=Parts
        fields='__all__'

class VendorForm(forms.ModelForm):
    class Meta:
        model=Vendor
        fields='__all__'

class VendorPartForm(forms.ModelForm):
    class Meta:
        model=VendorPart
        fields='__all__'

class RFQForm(forms.ModelForm):
    class Meta:
        model=RFQ
        fields='__all__'

class RFQItemForm(forms.ModelForm):
    class Meta:
        model=RFQItem
        fields='__all__'

class RFQVendorForm(forms.ModelForm):
    class Meta:
        model=RFQVendor
        fields='__all__'

class VendorQuotationForm(forms.ModelForm):
    class Meta:
        model=VendorQuotation
        fields= ['quotation_number','quotation_date','valid_until','delivery_terms','document',]

class VendorQuotationItemForm(forms.ModelForm):
    class Meta:
        model=VendorQuotationItem
        fields=['part','quantity','quoted_price','gst_percentage','lead_time_delays',]
        widgets = {'part': forms.Select(attrs={'readonly': 'readonly'}),
            'quantity': forms.NumberInput(attrs={'readonly': 'readonly'}),}

class BPOForm(forms.ModelForm):
    class Meta:
        model=BPO
        fields='__all__'

class InvoiceForm(forms.ModelForm):
    class Meta:
        model=Invoice
        fields='__all__'

class GoodsReciptForm(forms.ModelForm):
    class Meta:
        model=GoodsReceipt
        fields='__all__'

class BOMForm(forms.ModelForm):
    class Meta:
        model=BOM
        fields= ['product_name','description','revision_number','is_active',]

class BOMItemForm(forms.ModelForm):
    class Meta:
        model = BOMItem
        fields = ['part','quantity','unit','wastage_percentage','remarks',]


class BOMExcelUploadForm(forms.Form):
    bom_name = forms.CharField(max_length=255)
    revision_number = forms.CharField(max_length=50)
    excel_file = forms.FileField()
    production_quantity = forms.IntegerField()
    auto_generate_quotation = forms.BooleanField(required=False,initial=True)


class PartsExcelUploadForm(forms.Form):
    excel_file = forms.FileField()

