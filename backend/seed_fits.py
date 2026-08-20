import os
from app import create_app, db
from models import Fit

# Initial list of fits for the WeWear database seed
INITIAL_FITS = [
    # General
    "Slim", "Regular", "Relaxed", "Athletic", "Oversized",
    
    # Bottoms
    "Skinny", "Straight", "Tapered", "Bootcut", "Flare", "Wide-Leg",
    
    # Tops/Outerwear
    "Fitted", "Compression", "Loose", "Draped"
]

def seed_fits():
    """
    Populates the fits table with the initial list of approved fits.
    Checks for existence before adding to prevent duplicates.
    """
    app = create_app()
    with app.app_context():
        print("Starting to seed fits...")
        
        existing_fits = {fit.name.lower() for fit in Fit.query.all()}
        fits_added = 0

        for fit_name in INITIAL_FITS:
            if fit_name.lower() not in existing_fits:
                new_fit = Fit(name=fit_name, is_approved=True)
                db.session.add(new_fit)
                existing_fits.add(fit_name.lower())
                fits_added += 1
        
        if fits_added > 0:
            db.session.commit()
            print(f"Successfully seeded {fits_added} new fits.")
        else:
            print("No new fits to seed. Database is already up to date.")

if __name__ == '__main__':
    seed_fits()