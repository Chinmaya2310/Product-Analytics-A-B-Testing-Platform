"""Seed Data Generator — generates 500 users, ~50k events, 3 experiments."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../.."))

import uuid, random
from datetime import datetime, timedelta
import numpy as np
from backend.database import SessionLocal, init_db
from backend.models.user import User
from backend.models.event import Event
from backend.models.experiment import Experiment, ExperimentAssignment

CHANNELS = ["organic","paid_search","social","referral","email"]
PLANS = ["free","free","free","pro","enterprise"]
COUNTRIES = ["US","UK","IN","DE","BR","CA","AU","FR"]
PLATFORMS = ["web","web","ios","android"]

def rts(days_max, days_min=0):
    return datetime.utcnow() - timedelta(days=random.randint(days_min, days_max), hours=random.randint(0,23), minutes=random.randint(0,59))

def seed_users(db, n=500):
    users = [User(id=f"user_{i:04d}", email=f"user{i}@example.com", created_at=rts(90),
                  country=random.choice(COUNTRIES), acquisition_channel=random.choice(CHANNELS),
                  plan=random.choice(PLANS), is_active=random.random()>0.1,
                  lifetime_value=round(random.uniform(0,500),2), session_count=random.randint(1,100)) for i in range(n)]
    db.bulk_save_objects(users); db.commit()
    print(f"Seeded {n} users"); return users

def seed_events(db, user_ids):
    TYPES = ["signup","login","page_view","add_to_cart","checkout_start","purchase","session_start","session_end","feature_used","page_view","login"]
    WEIGHTS = [5,20,30,10,6,4,25,20,15,30,20]
    events = []
    for uid in user_ids:
        for _ in range(random.randint(20, 200)):
            etype = random.choices(TYPES, weights=WEIGHTS)[0]
            props = {}
            if etype == "purchase": props = {"amount": round(random.uniform(9.99, 199.99), 2), "currency": "USD", "product_id": f"prod_{random.randint(1,50):03d}"}
            elif etype == "add_to_cart": props = {"product_id": f"prod_{random.randint(1,50):03d}"}
            events.append(Event(id=str(uuid.uuid4()), user_id=uid, event_type=etype, properties=props, timestamp=rts(90), session_id=str(uuid.uuid4())[:8], platform=random.choice(PLATFORMS)))
    db.bulk_save_objects(events); db.commit()
    print(f"Seeded {len(events)} events")

def seed_experiments(db, user_ids):
    exps = [
        {"id":"exp_checkout_flow","name":"New Checkout Flow","description":"2-step vs 4-step checkout","variants":[{"name":"control","weight":0.5},{"name":"simplified_checkout","weight":0.5}],"primary_metric":"purchase","base":0.12,"lift":0.03},
        {"id":"exp_pricing_page","name":"Pricing Page Redesign","description":"Annual vs monthly pricing","variants":[{"name":"monthly_first","weight":0.5},{"name":"annual_first","weight":0.5}],"primary_metric":"signup","base":0.08,"lift":0.015},
        {"id":"exp_onboarding","name":"Onboarding Flow v2","description":"Wizard vs video tutorial","variants":[{"name":"video","weight":0.5},{"name":"interactive","weight":0.5}],"primary_metric":"feature_used","base":0.35,"lift":0.05},
    ]
    selected = random.sample(user_ids, min(300, len(user_ids)))
    for ed in exps:
        db.add(Experiment(id=ed["id"],name=ed["name"],description=ed["description"],variants=ed["variants"],primary_metric=ed["primary_metric"],significance_level=0.05,power=0.80,minimum_detectable_effect=0.02,required_sample_size=1500,status="running",started_at=rts(30)))
        db.flush()
        assignments = []
        for uid in selected:
            variant = "control" if random.random() < 0.5 else ed["variants"][1]["name"]
            rate = ed["base"] + (ed["lift"] if variant != "control" else 0)
            converted = random.random() < rate
            assignments.append(ExperimentAssignment(id=str(uuid.uuid4()),experiment_id=ed["id"],user_id=uid,variant=variant,assigned_at=rts(25),converted=converted,converted_at=rts(20) if converted else None,conversion_value=round(random.uniform(9.99,99.99),2) if converted else None))
        db.bulk_save_objects(assignments)
    db.commit()
    print(f"Seeded {len(exps)} experiments")

def main():
    print("Seeding analytics platform...")
    init_db()
    db = SessionLocal()
    try:
        db.query(ExperimentAssignment).delete(); db.query(Experiment).delete()
        db.query(Event).delete(); db.query(User).delete(); db.commit()
        users = seed_users(db); seed_events(db, [u.id for u in users]); seed_experiments(db, [u.id for u in users])
        print("Seeding complete!")
    finally:
        db.close()

if __name__ == "__main__":
    main()
