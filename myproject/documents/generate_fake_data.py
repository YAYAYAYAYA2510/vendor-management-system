import pandas as pd
from faker import Faker
import random


fake = Faker()

parts_list = ["Ink Tube","Ball Tip","Spring","Outer Body","Grip","Cap","Clip","Refill Cartridge","Metal Tip","Rubber Grip"]
parts_data = []
for i, part in enumerate(parts_list, start=1):
    parts_data.append({
        "part_id": f"PAR{i:03d}",
        "part_name": part,
        "description": f"{part} used in ballpoint pen",
        "material_type": random.choice(["Plastic", "Metal", "Rubber"]),
        "unit": "Nos"
    })
parts_df = pd.DataFrame(parts_data)
parts_df.to_excel("parts.xlsx", index=False)

vendors_data = []
for i in range(20):
    vendors_data.append({
        "vendor_id": f"VEN{i+1:03d}",
        "owner_name": fake.name(),
        "company_name": fake.company(),
        "email": fake.email(),
        "phone": fake.phone_number(),
        "address": fake.address(),
        "city": fake.city(),
        "country": "India",
        "gst_number": fake.bothify(text="29ABCDE####F1Z5"),
        "gst_percentage": 18,
        "status": random.choice(["NEW", "TRIAL", "APPROVED"]),
    })
vendors_df = pd.DataFrame(vendors_data)
vendors_df.to_excel("vendors.xlsx", index=False)

vendor_parts = []
for vendor in vendors_data:
    supplied_parts = random.sample(parts_data, random.randint(2, 5))
    for part in supplied_parts:
        vendor_parts.append({
            "vendor_id": vendor["vendor_id"],
            "part_id": part["part_id"],
            "unit_price": round(random.uniform(1, 20), 2),
            "gst_percentage": 18,
            "lead_time_delays": random.randint(1, 10),
            "minimum_order_quantity": random.randint(10, 100),
        })
vendor_parts_df = pd.DataFrame(vendor_parts)
vendor_parts_df.to_excel("vendor_parts.xlsx", index=False)


bom_data = [{"bom_id": "BOM001","product_name": "Ballpoint Pen","description": "Standard blue ballpoint pen","revision_number": "R1"}]
bom_df = pd.DataFrame(bom_data)
bom_df.to_excel("bom.xlsx", index=False)


bom_items = []
for part in parts_data:
    bom_items.append({
        "bom_id": "BOM001",
        "part_id": part["part_id"],
        "quantity": random.randint(1, 5),
        "unit": "Nos",
        "wastage_percentage": round(random.uniform(0, 5), 2)
    })
bom_items_df = pd.DataFrame(bom_items)
bom_items_df.to_excel("bom_items.xlsx", index=False)
print("Excel files generated successfully!")