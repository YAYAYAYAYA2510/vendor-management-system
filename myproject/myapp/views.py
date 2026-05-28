from django.shortcuts import render,redirect
from .models import *
from .forms import *
from django.forms import inlineformset_factory
from decimal import Decimal
import random,re
from datetime import date, timedelta
from services import *
import pandas as pd
from django.contrib import messages


def index(request):
    rfqs = RFQ.objects.all()
    rfq_vendors = RFQVendor.objects.all()
    return render(request,'index.html',{'rfqs': rfqs,'rfq_vendors': rfq_vendors,})

def dashboard_view(request):
    part_form = PartForm(prefix='part')
    vendor_form = VendorForm(prefix='vendor')
    vendor_part_form = VendorPartForm(prefix='vendorpart')
    rfq_form = RFQForm(prefix='rfq')
    rfq_item_form = RFQItemForm(prefix='rfq_item')
    rfq_vendor_form = RFQVendorForm(prefix='rfq_vendor')
    if request.method == 'POST':
        if 'part_submit' in request.POST:
            part_form = PartForm(request.POST,prefix='part')
            if part_form.is_valid():
                part_form.save()
                return redirect('forms')
        elif 'vendor_submit' in request.POST:
            vendor_form = VendorForm(request.POST,request.FILES,prefix='vendor')
            if vendor_form.is_valid():
                vendor_form.save()
                return redirect('forms')
        elif 'vendorpart_submit' in request.POST:
            vendor_part_form = VendorPartForm(request.POST,prefix='vendorpart')
            if vendor_part_form.is_valid():
                vendor_part_form.save()
                return redirect('forms')
        elif 'rfq_submit' in request.POST:
            rfq_form = RFQForm(request.POST,prefix='rfq')
            if rfq_form.is_valid():
                rfq_form.save()
                return redirect('forms')
        elif 'rfq_item_submit' in request.POST:
            rfq_item_form = RFQItemForm(request.POST,prefix='rfq_item')
            if rfq_item_form.is_valid():
                rfq_item=rfq_item_form.save()
                selected_part = rfq_item.part
                matching_vendor_parts = VendorPart.objects.filter(part=selected_part)
                for vp in matching_vendor_parts:
                    RFQVendor.objects.get_or_create(rfq=rfq_item.rfq,vendor=vp.vendor,defaults={'status': 'SENT'})
                return redirect('forms')
        elif 'rfq_vendor_submit' in request.POST:
            rfq_vendor_form = RFQVendorForm(request.POST,prefix='rfq_vendor')
            if rfq_vendor_form.is_valid():
                rfq_vendor_form.save()
                
                return redirect('forms')
    context = {'part_form': part_form,'vendor_form': vendor_form,'vendor_part_form': vendor_part_form,
        'rfq_form': rfq_form,'rfq_item_form': rfq_item_form,'rfq_vendor_form': rfq_vendor_form,
        'parts': Parts.objects.all(),'vendors': Vendor.objects.all(),'vendor_parts': VendorPart.objects.all(),
        'rfqs': RFQ.objects.all(),'rfq_items': RFQItem.objects.all(),'rfq_vendors': RFQVendor.objects.all(),
    }
    return render(request,'forms.html',context)

def create_vendor_quotation(request, rfq_vendor_id):
    rfq_vendor = RFQVendor.objects.get(id=rfq_vendor_id)
    rfq = rfq_vendor.rfq
    rfq_items = RFQItem.objects.filter(rfq=rfq)
    QuotationItemFormSet = inlineformset_factory(VendorQuotation,VendorQuotationItem,form=VendorQuotationItemForm,extra=len(rfq_items),can_delete=False)
    formset=None
    if request.method == 'POST':
        form = VendorQuotationForm(request.POST,request.FILES)
        if form.is_valid():
            quotation = form.save(commit=False)
            quotation.rfq_vendor = rfq_vendor
            quotation.save()
            formset = QuotationItemFormSet(request.POST,instance=quotation)
            if formset.is_valid():
                items = formset.save()
                total = 0
                for item in items:
                    total += item.subtotal
                quotation.total_amount = total
                quotation.save()
                rfq_vendor.status = 'RESPONDED'
                rfq_vendor.save()
                return redirect('quotation_comparison',rfq.id)
    else:
        form = VendorQuotationForm()
        quotation = VendorQuotation(rfq_vendor=rfq_vendor)
        formset = QuotationItemFormSet(instance=quotation)
        for form_item, rfq_item in zip(formset.forms,rfq_items):
            form_item.initial['part'] = rfq_item.part
            form_item.initial['quantity'] = rfq_item.quantity
    return render(request,'create_quotation.html',{'form': form,'formset': formset,'rfq_vendor': rfq_vendor,})

def quotation_comparison(request, rfq_id):
    rfq = RFQ.objects.get(id=rfq_id)
    quotations = VendorQuotation.objects.filter(rfq_vendor__rfq=rfq).prefetch_related('quotation_parts')
    comparison_data = []
    for quotation in quotations:
        # print("Quotation:",quotation.quotation_number)
        # print("Items:",quotation.quotation_parts.count())
        for item in quotation.quotation_parts.all():
            comparison_data.append({
                'vendor':quotation.rfq_vendor.vendor.company_name,'part':item.part.part_name,'quantity':item.quantity,'price':item.quoted_price,
                'gst':item.gst_percentage,'delivery':item.lead_time_delays,'subtotal':item.subtotal,})
            # print(comparison_data)
    return render(request,'comparison.html',{'rfq': rfq,'comparison_data': comparison_data,})

def create_bom(request):
    BOMItemFormSet = inlineformset_factory(BOM,BOMItem,form=BOMItemForm,extra=1,can_delete=True)
    if request.method == 'POST':
        form = BOMForm(request.POST)
        formset = BOMItemFormSet(request.POST)
        if form.is_valid() and formset.is_valid:
            bom = form.save()
            formset.instance=bom
            if formset.is_valid():
                formset.save()
                return redirect('bom_list')
    else:
        form = BOMForm()
        formset = BOMItemFormSet()
    return render(request,'create_bom.html',{'form': form,'formset': formset,})

def bom_list(request):
    boms = BOM.objects.all()
    return render(request,'bom_list.html',{'boms': boms})

def generate_rfq_from_bom(request, bom_id):
    bom = BOM.objects.get(id=bom_id)
    if request.method == "POST":
        production_qty = Decimal(request.POST.get("quantity"))
        mode = request.POST.get("mode")
        rfq = RFQ.objects.create(rfq_number=generate_custom_id(RFQ,"RFQ","rfq_number"),title=f"RFQ for {bom.product_name}",description="Auto-generated from BOM")
        for item in bom.bom_items.all():
            total_qty = (Decimal(str(item.quantity))*Decimal(str(production_qty)))
            RFQItem.objects.create(rfq=rfq,part=item.part,quantity=total_qty,remarks=f"Generated from BOM {bom.bom_id}")
        auto_map_vendors(rfq)
        if mode == "AUTO":
            auto_generate_quotations(rfq)
            best = run_ai_comparison(rfq)
            create_po_from_ai(best)
            return redirect('quotation_comparison',rfq.id)
        else:
            return redirect('rfq_detail',rfq.id)
    return render(request,'enter_quantity.html',{'bom': bom})

def auto_map_vendors(rfq):
    parts = RFQItem.objects.filter(rfq=rfq).values_list('part', flat=True)
    vendor_parts = VendorPart.objects.filter(part__in=parts)
    vendors = set(vp.vendor for vp in vendor_parts)
    for vendor in vendors:
        RFQVendor.objects.get_or_create(rfq=rfq,vendor=vendor,defaults={"status": "SENT"})

def auto_generate_quotations(rfq):
    rfq_vendors = RFQVendor.objects.filter(rfq=rfq)
    for rv in rfq_vendors:
        quotation = VendorQuotation.objects.create(rfq_vendor=rv,quotation_number=generate_custom_id(VendorQuotation,"QUO", "quotation_number"),quotation_date=date.today(),valid_until=date.today() + timedelta(days=7),status="PENDING")
        total = Decimal("0")
        for item in rfq.items.all():
            vp = VendorPart.objects.filter(vendor=rv.vendor,part=item.part).first()
            if not vp:
                continue
            multiplier = Decimal(str(random.uniform(0.9, 1.2)))
            price = (Decimal(str(vp.unit_price))*multiplier)
            subtotal = ( price * Decimal(str(item.quantity)))
            VendorQuotationItem.objects.create(quotation=quotation,part=item.part,quantity=item.quantity,quoted_price=round(price, 2),gst_percentage=vp.gst_percentage,lead_time_delays=vp.lead_time_delays,subtotal=round(subtotal, 2))
            total += subtotal
        quotation.total_amount = round(total, 2)
        quotation.save()
        rv.status = "RESPONDED"
        rv.save()

def run_ai_comparison(rfq):
    quotations = VendorQuotation.objects.filter(rfq_vendor__rfq=rfq)
    results = []
    for quotation in quotations:
        vendor = quotation.rfq_vendor.vendor
        items = quotation.quotation_parts.all()
        total_price = sum(item.subtotal for item in items)
        avg_delivery = sum(item.lead_time_delays for item in items) / len(items)
        price_score = 1000 / float(total_price)
        delivery_score = 100 / avg_delivery
        vp = VendorPart.objects.filter(vendor=vendor).first()
        quality_score = float(vp.quality_score) if vp and vp.quality_score else 50
        risk_score = 100 - (quality_score * 0.5)
        overall_score = (price_score * 0.4 +delivery_score * 0.3 +quality_score * 0.2 +(100 - risk_score) * 0.1)
        result = AIComparisonResult.objects.create(rfq=rfq,vendor=vendor,quotation_match_score=90, price_score=price_score,quality_score=quality_score,delivery_score=delivery_score,risk_score=risk_score,overall_score=overall_score,recommended=False,ai_reason="Auto-evaluated")
        results.append(result)    
    best = max(results, key=lambda x: x.overall_score)
    best.recommended = True
    best.save()
    return best

def create_po_from_ai(best_result):
    vendor = best_result.vendor
    rfq = best_result.rfq
    quotation = VendorQuotation.objects.get(rfq_vendor__vendor=vendor,rfq_vendor__rfq=rfq)
    po = PurchaseOrder.objects.create(
        vendor=vendor,
        rfq=rfq,
        po_number=generate_custom_id(PurchaseOrder, "PO", "po_number"),po_date=date.today(),total_amount=quotation.total_amount,status="CREATED")
    for item in quotation.quotation_parts.all():
        PurchaseOrderItem.objects.create(purchase_order=po,part=item.part,quotation_item=item,quantity=item.quantity,unit_price=item.quoted_price,gst_percentage=item.gst_percentage,subtotal=item.subtotal)
    return po

def run_ai_view(request, rfq_id):
    rfq = RFQ.objects.get(id=rfq_id)
    best = run_ai_comparison(rfq)
    po = create_po_from_ai(best)
    return redirect(request,'po_detail', po.id)

def rfq_detail(request, rfq_id):
    rfq = RFQ.objects.get(id=rfq_id)
    items = rfq.items.all()
    vendors = rfq.rfq_vendors.all()
    return render(request,'rfq/rfq_detail.html',{'rfq': rfq,'items': items,'vendors': vendors,})

def create_goods_receipt(request, po_id):
    po = PurchaseOrder.objects.get(id=po_id)
    if request.method == 'POST':
        status = request.POST.get('received_status')
        inspection = (request.POST.get('inspection')== 'on')
        quality = (request.POST.get('quality')== 'on')
        GoodsReceipt.objects.create(purchase_order=po,vendor=po.vendor,received_date=date.today(),received_status=status,inspection_status=inspection,quality_check_status=quality,)
        return redirect('po_detail', po.id)
    return render(request,'goods_receipt.html',{'po': po})

def run_fraud_analysis(invoice):
    po = invoice.purchase_order
    vendor = invoice.vendor
    fraud_score = 0
    duplicate_invoice = Invoice.objects.filter(invoice_number=invoice.invoice_number).exclude(id=invoice.id).exists()
    price_mismatch = (invoice.total_amount >po.total_amount)
    goods_receipt = po.goods_receipts.first()
    quantity_mismatch = False
    delivery_mismatch = False
    if goods_receipt:
        if goods_receipt.received_status != "RECEIVED":
            quantity_mismatch = True
            fraud_score += 20
        if not goods_receipt.quality_check_status:
            delivery_mismatch = True
            fraud_score += 20
    if duplicate_invoice:
        fraud_score += 40
    if price_mismatch:
        fraud_score += 30
    FraudAnalysis.objects.create(invoice=invoice,vendor=vendor,fraud_score=fraud_score,duplicate_invoice_flag=duplicate_invoice,price_mismatch_flag=price_mismatch,
                                 quantity_mismatch_flag=quantity_mismatch,delivery_mismatch_flag=delivery_mismatch,ai_remarks="AI fraud analysis completed")
    

def update_vendor_history(vendor):
    history, created = VendorHistory.objects.get_or_create(vendor=vendor)
    total_orders = PurchaseOrder.objects.filter(vendor=vendor).count()
    successful_orders = GoodsReceipt.objects.filter(vendor=vendor,received_status="RECEIVED").count()
    delayed_orders = GoodsReceipt.objects.filter(vendor=vendor,quality_check_status=False).count()
    fraud_cases = FraudAnalysis.objects.filter(vendor=vendor,fraud_score__gte=50).count()
    history.total_orders = total_orders
    history.successful_orders = successful_orders
    history.delayed_orders = delayed_orders
    history.fraud_cases = fraud_cases
    history.save()

def update_vendor_ai_rating(vendor):
    history = vendor.history
    performance = (history.successful_orders /max(history.total_orders, 1)) * 10
    delivery = max(10 - history.delayed_orders,1)
    fraud = max(10 - history.fraud_cases,1)
    overall = (performance +delivery +fraud) / 3
    VendorAIRating.objects.create(vendor=vendor, performance_rating=performance,price_rating=8,quality_rating=8,delivery_rating=delivery,compilance_rating=8,fraud_risk_rating=fraud,overall_rating=overall,ai_remarks="Updated from procurement cycle")

def upload_bom_excel(request):
    if request.method == 'POST':
        form = BOMExcelUploadForm(request.POST,request.FILES)
        if form.is_valid():
            excel_file = request.FILES['excel_file']
            production_qty = Decimal(str(form.cleaned_data['production_quantity']))
            auto_generate = form.cleaned_data['auto_generate_quotation']
            df = pd.read_excel(excel_file)
            df=df.fillna('')
            bom = BOM.objects.create(bom_id=generate_custom_id(BOM,'BOM','bom_id'),
                product_name=form.cleaned_data['bom_name'],revision_number=form.cleaned_data['revision_number'])
            for _, row in df.iterrows():
                part, created = Parts.objects.get_or_create(part_name=row['part_name'],defaults={'description': row['part_name'],'material_type': 'Raw Material','unit': row['unit'],})
                BOMItem.objects.create(bom=bom,part=part,quantity=Decimal(str(row['quantity'])),unit=row['unit'],wastage_percentage=Decimal(str(row['wastage_percentage'])),remarks=row['remarks'])
            rfq = RFQ.objects.create(rfq_number=generate_custom_id(RFQ,'RFQ','rfq_number'),title=f'RFQ for {bom.product_name}',description='Auto generated from uploaded BOM')
            for item in bom.bom_items.all():
                total_qty = (Decimal(str(item.quantity))* production_qty)
                RFQItem.objects.create(rfq=rfq,part=item.part,quantity=total_qty,remarks=f'Generated from BOM {bom.bom_id}')
            auto_map_vendors(rfq)
            if auto_generate:
                auto_generate_quotations(rfq)
                best = run_ai_comparison(rfq)
                if best:
                    create_po_from_ai(best)
            return redirect('quotation_comparison', rfq.id)
    else:
        form = BOMExcelUploadForm()
    return render(request,'upload_bom_excel.html',{'form': form,})

def procurement_dashboard(request, rfq_id):
    rfq = RFQ.objects.get(id=rfq_id)
    rfq_vendors = RFQVendor.objects.filter(rfq=rfq).select_related('vendor')
    quotations = VendorQuotation.objects.filter(rfq_vendor__rfq=rfq)
    ai_results = AIComparisonResult.objects.filter(rfq=rfq).order_by('-overall_score')
    purchase_orders = PurchaseOrder.objects.filter(rfq=rfq)
    context = {'rfq': rfq,'rfq_vendors': rfq_vendors,'quotations': quotations,'ai_results': ai_results,'purchase_orders': purchase_orders,}
    return render(request,'procurement_dashboard.html',context)

def upload_bom_excel(request):
    if request.method == 'POST':
        form = BOMExcelUploadForm(request.POST,request.FILES)
        if form.is_valid():
            try:
                rfq = process_bom_excel(
                    excel_file=request.FILES['excel_file'],
                    bom_name=form.cleaned_data['bom_name'],
                    revision_number=form.cleaned_data['revision_number'],
                    production_qty=form.cleaned_data['production_quantity'],
                    auto_generate=form.cleaned_data['auto_generate_quotation'])
                messages.success(request,'BOM uploaded successfully')
                return redirect('procurement_dashboard',rfq.id)
            except Exception as e:
                messages.error(request,str(e))
    else:
        form = BOMExcelUploadForm()
    return render(request,'upload_bom_excel.html',{'form': form})


def validate_bom_excel(df):
    REQUIRED_COLUMNS = ['part_name','quantity','unit','wastage_percentage']
    missing_columns = []
    for column in REQUIRED_COLUMNS:
        if column not in df.columns:
            missing_columns.append(column)
    if missing_columns:
        raise ValueError(f'Missing columns: {missing_columns}')
    if not pd.api.types.is_numeric_dtype(df['quantity']):
        raise ValueError('Quantity column must be numeric')
    if not pd.api.types.is_numeric_dtype(df['wastage_percentage']):
        raise ValueError('Wastage percentage must be numeric')
    if df['part_name'].isnull().any():
        raise ValueError('Part name cannot be empty')
    if (df['quantity'] <= 0).any():
        raise ValueError('Quantity must be greater than zero')
    duplicates = df[
        df.duplicated(subset=['part_name'],keep=False)]
    if not duplicates.empty:
        raise ValueError('Duplicate parts found in Excel')
    return True

def process_bom_excel(excel_file,bom_name,revision_number,production_qty,auto_generate=True):
    if not excel_file.name.endswith('.xlsx'):
        raise ValueError('Only .xlsx files allowed')
    df = pd.read_excel(excel_file)
    df=df.fillna('')
    validate_bom_excel(df)
    with transaction.atomic():
        bom = BOM.objects.create(bom_id=generate_custom_id(BOM,'BOM','bom_id'),product_name=bom_name,revision_number=revision_number)
        for _, row in df.iterrows():
            part_name = clean_excel_text(row['part_name'])
            part = Parts.objects.filter( part_name__iexact=part_name).first()
            if not part:
                raise ValueError(f'Part not found: {part_name}')
            BOMItem.objects.create(
                bom=bom,part=part,quantity=Decimal(str(row['quantity'])),unit=row['unit'],
                wastage_percentage=Decimal(str(row['wastage_percentage'])),remarks=row['remarks'])
        rfq = RFQ.objects.create(rfq_number=generate_custom_id(RFQ,'RFQ','rfq_number'),title=f'RFQ for {bom.product_name}',description='Generated from Excel BOM')
        for item in bom.bom_items.all():
            total_qty = (Decimal(str(item.quantity))* Decimal(str(production_qty)))
            RFQItem.objects.create(rfq=rfq,part=item.part,quantity=total_qty,remarks=f'Generated from {bom.bom_id}')
        auto_map_vendors(rfq)
        if auto_generate:
            auto_generate_quotations(rfq)
            best = run_ai_comparison(rfq)
            if best:
                create_po_from_ai(best)
        return rfq
    


def upload_parts_excel(request):
    if request.method == "POST":
        form = PartsExcelUploadForm(request.POST,request.FILES)
        if form.is_valid():
            excel_file = request.FILES["excel_file"]
            parts_df = pd.read_excel(excel_file)
            parts_df.columns = (parts_df.columns.str.strip().str.lower())
            required_columns = ["part_id","part_name","description","material_type","unit" ]
            missing = [col for col in required_columns if col not in parts_df.columns]
            if missing:
                messages.error(request,f"Missing columns: {missing}")
                return redirect("upload_parts_excel")
            for _, row in parts_df.iterrows():
                Parts.objects.update_or_create(
                    part_id=str(row["part_id"]).strip(),
                    defaults={"part_name": clean_excel_text(row["part_name"]), "description": str( row.get( "description", "" )).strip(), "material_type": str( row.get( "material_type","Raw Material")).strip(),"unit": str(row.get("unit", "Nos")).strip(),})
            messages.success(request,"Parts imported successfully")
            return redirect("index")
    else:
        form = PartsExcelUploadForm()
    return render(request,"upload_parts_excel.html",{"form": form})

def clean_excel_text(value):
    if pd.isna(value):
        return ''
    value = str(value)
    value = value.replace('\xa0', ' ')
    value = value.replace('\n', ' ')
    value = value.replace('\t', ' ')
    value = re.sub(r'\s+', ' ', value)
    return value.strip()

def part_list(request):
    parts=Parts.objects.all()
    return render(request,'parts_list.html',{'parts':parts})

def inventory(request):
    parts=Parts.objects.all()
    return render(request,'inventory.html',{'parts':parts})