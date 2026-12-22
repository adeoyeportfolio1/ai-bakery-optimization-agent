# ============================================================
# STAGE 6 — CAPSTONE
# Lab 6.3a: Generate & Clean 200 Customer Messages (PII stripped)
#
# Output: data/raw/customer_messages.csv
#         data/processed/customer_messages_clean.csv
# ============================================================

import re
import random
import pandas as pd
from pathlib import Path

Path("data/raw").mkdir(parents=True, exist_ok=True)
Path("data/processed").mkdir(parents=True, exist_ok=True)

random.seed(42)

templates = [
    ("Order Request", "Hi! I need a birthday cake for Saturday. Can I get a chocolate 8-inch with buttercream? Call me at 555-0142 or email {email}."),
    ("Order Request", "Hello, do you have vegan or dairy-free options for a 10-inch cake next week? My name is {name}, phone {phone}."),
    ("Allergen Question", "Does your red velvet cake contain nuts? My daughter has a severe peanut allergy. Please reply to {email}."),
    ("Complaint", "I ordered a cinnamon roll box yesterday and they were stale. I want a refund. My number is {phone}."),
    ("Catering/Event", "We are hosting a 50-person office party on the 20th. Can you quote a sheet cake and 100 croissants? Email {email}."),
    ("Order Request", "Can I place a rush order for tomorrow? I know it is short notice — need an 8-inch vanilla cake with 'Happy Graduation'."),
    ("General/Other", "What are your bakery opening hours on Sunday? Do you sell sourdough loaves daily?"),
    ("Complaint", "The cake I picked up was missing the message I asked for. Please call {phone} to fix this."),
    ("Allergen Question", "Is your sourdough completely dairy-free? I am lactose intolerant and want to be sure before ordering."),
    ("Order Request", "I would like a 6-inch red velvet with cream cheese for Friday at 3 PM. Deposit can be paid today."),
]

names = ["Alice", "Ben", "Chloe", "David", "Eva", "Femi", "Grace", "Hassan", "Ivy", "Jack"]
emails = ["customer1@example.com", "customer2@example.com", "buyer@example.net", "cakefan@example.org"]
phones = ["555-0101", "555-0199", "555-0142", "555-0188"]

rows = []
for i in range(200):
    cat, text = random.choice(templates)
    text = text.format(
        name=random.choice(names),
        email=random.choice(emails),
        phone=random.choice(phones),
    )
    rows.append({
        "message_id": f"MSG-{i+1:04d}",
        "raw_timestamp": f"2024-11-{(i % 28) + 1:02d} {random.randint(8, 20)}:{random.randint(0,59):02d}",
        "category_hint": cat,
        "message_text": text,
    })

raw_df = pd.DataFrame(rows)
raw_df.to_csv("data/raw/customer_messages.csv", index=False)

# Clean: strip PII (emails, phone numbers, names) before AI processing
def strip_pii(text: str) -> str:
    text = re.sub(r"[\w\.-]+@[\w\.-]+", "[EMAIL_REDACTED]", text)
    text = re.sub(r"\b\d{3}-\d{4}\b", "[PHONE_REDACTED]", text)
    text = re.sub(r"\b(Alice|Ben|Chloe|David|Eva|Femi|Grace|Hassan|Ivy|Jack)\b", "[NAME_REDACTED]", text)
    return text

clean_df = raw_df.copy()
clean_df["clean_text"] = clean_df["message_text"].apply(strip_pii)
clean_df["char_length"] = clean_df["clean_text"].str.len()
clean_df.to_csv("data/processed/customer_messages_clean.csv", index=False)

print(f"Generated {len(raw_df)} raw messages -> data/raw/customer_messages.csv")
print(f"Cleaned {len(clean_df)} messages (PII stripped) -> data/processed/customer_messages_clean.csv")
print("Sample clean message:", clean_df["clean_text"].iloc[0])