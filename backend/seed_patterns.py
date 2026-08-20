import os
from app import create_app, db
from models import Pattern

# Initial list of patterns for the WeWear database seed
INITIAL_PATTERNS = [
    "Solid", "Striped (Vertical, Horizontal)", "Polka Dot", "Checkered", "Gingham", 
    "Plaid", "Houndstooth", "Floral", "Paisley", "Geometric", "Abstract", 
    "Animal Print (Leopard, Zebra, Snake)", "Camouflage", "Graphic Print", "Tie-Dye"
]

def seed_patterns():
    """
    Populates the patterns table with the initial list of approved patterns.
    Checks for existence before adding to prevent duplicates.
    """
    app = create_app()
    with app.app_context():
        print("Starting to seed patterns...")
        
        existing_patterns = {pattern.name.lower() for pattern in Pattern.query.all()}
        patterns_added = 0

        for pattern_name in INITIAL_PATTERNS:
            if pattern_name.lower() not in existing_patterns:
                new_pattern = Pattern(name=pattern_name, is_approved=True)
                db.session.add(new_pattern)
                existing_patterns.add(pattern_name.lower())
                patterns_added += 1
        
        if patterns_added > 0:
            db.session.commit()
            print(f"Successfully seeded {patterns_added} new patterns.")
        else:
            print("No new patterns to seed. Database is already up to date.")

if __name__ == '__main__':
    seed_patterns()