import os
from app import create_app, db
from models import Fabric

# Initial list of fabrics for the WeWear database seed
INITIAL_FABRICS = [
    # Natural Fibers
    "Cotton", "Linen", "Silk", "Wool", "Cashmere", "Hemp",
    
    # Semi-Synthetic
    "Rayon", "Modal", "Lyocell (Tencel)", "Viscose",
    
    # Synthetic Fibers
    "Polyester", "Nylon", "Spandex (Elastane)", "Acrylic",
    
    # Material Types
    "Denim", "Leather (Faux & Genuine)", "Suede", "Velvet", "Corduroy", "Fleece", "Lace", "Knit"
]

def seed_fabrics():
    """
    Populates the fabrics table with the initial list of approved fabrics.
    Checks for existence before adding to prevent duplicates.
    """
    app = create_app()
    with app.app_context():
        print("Starting to seed fabrics...")
        
        existing_fabrics = {fabric.name.lower() for fabric in Fabric.query.all()}
        fabrics_added = 0

        for fabric_name in INITIAL_FABRICS:
            if fabric_name.lower() not in existing_fabrics:
                new_fabric = Fabric(name=fabric_name, is_approved=True)
                db.session.add(new_fabric)
                existing_fabrics.add(fabric_name.lower())
                fabrics_added += 1
        
        if fabrics_added > 0:
            db.session.commit()
            print(f"Successfully seeded {fabrics_added} new fabrics.")
        else:
            print("No new fabrics to seed. Database is already up to date.")

if __name__ == '__main__':
    seed_fabrics()