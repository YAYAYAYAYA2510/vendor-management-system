import os
import django
import pandas as pd
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "myproject.settings")
django.setup()
from myapp.models import Parts, Vendor, VendorPart, BOM, BOMItem
from myapp.views import clean_excel_text
from myapp.models import Parts


parts_df = pd.read_excel("parts.xlsx")
parts_df.columns = (parts_df.columns.str.strip().str.lower())
for _, row in parts_df.iterrows():
    part_id = str(row["part_id"]).strip()
    Parts.objects.update_or_create(
        part_id=part_id,
        defaults={
            "part_name": clean_excel_text(row["part_name"]).strip(),
            "description": str(row.get("description", "")).strip(),
            "material_type": str(row.get("material_type", "Raw Material")).strip(),
            "unit": str(row.get("unit", "Nos")).strip(),})
print("Parts imported successfully")

vendors_df = pd.read_excel("vendors.xlsx")
for _, row in vendors_df.iterrows():
    Vendor.objects.update_or_create(
    vendor_id=row["vendor_id"],
    defaults={"owner_name": row["owner_name"],"company_name": row["company_name"],"email": row["email"],"phone": row["phone"],"address": row["address"],"city": row["city"],"country": row["country"],"gst_number": row["gst_number"],"gst_percentage": row["gst_percentage"],"status": row["status"],})

vp_df = pd.read_excel("vendor_parts.xlsx")
for _, row in vp_df.iterrows():
    vendor = Vendor.objects.get(vendor_id=row["vendor_id"])
    part = Parts.objects.get(part_id=row["part_id"])
    VendorPart.objects.update_or_create(
    vendor=vendor,
    part=part,
    defaults={"unit_price": row["unit_price"],"gst_percentage": row["gst_percentage"],"lead_time_delays": row["lead_time_delays"],"minimum_order_quantitiy": row["minimum_order_quantity"],})

bom_df = pd.read_excel("bom.xlsx")
for _, row in bom_df.iterrows():
    BOM.objects.update_or_create(bom_id=row["bom_id"],defaults={"product_name": row["product_name"],"description": row["description"],"revision_number": row["revision_number"]})

bom_items_df = pd.read_excel("bom_items.xlsx")
for _, row in bom_items_df.iterrows():
    bom = BOM.objects.get(bom_id=row["bom_id"])
    part = Parts.objects.get(part_id=row["part_id"])
    BOMItem.objects.update_or_create(
    bom=bom,
    part=part,
    defaults={"quantity": row["quantity"],"unit": row["unit"],"wastage_percentage": row["wastage_percentage"],})

print("Data imported successfully!")