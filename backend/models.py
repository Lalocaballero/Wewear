from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON
from datetime import datetime
import json
from flask import current_app
from itsdangerous import URLSafeTimedSerializer as Serializer

db = SQLAlchemy()

# Association table for many-to-many relationship between outfits and clothing items
outfit_items = db.Table('outfit_items',
    db.Column('outfit_id', db.Integer, db.ForeignKey('outfit.id'), primary_key=True),
    db.Column('clothing_item_id', db.Integer, db.ForeignKey('clothing_item.id'), primary_key=True)
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    google_id = db.Column(db.String(255), unique=True, nullable=True)
    is_verified = db.Column(db.Boolean, nullable=False, default=False)
    is_admin = db.Column(db.Boolean, nullable=False, default=False)
    is_premium = db.Column(db.Boolean, nullable=False, default=False)
    is_suspended = db.Column(db.Boolean, nullable=False, default=False)
    suspension_end_date = db.Column(db.DateTime, nullable=True)
    is_banned = db.Column(db.Boolean, nullable=False, default=False)
    location = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    last_login_at = db.Column(db.DateTime, nullable=True)

    has_completed_onboarding = db.Column(db.Boolean, nullable=False, default=False)
    has_seen_app_tour = db.Column(db.Boolean, nullable=False, default=False)
    
    display_name = db.Column(db.String(80), nullable=True)
    profile_image_url = db.Column(db.String(255), nullable=True)
    age = db.Column(db.Integer, nullable=True)
    gender = db.Column(db.String(30), nullable=True)
    subscription_id = db.Column(db.String(255), nullable=True)

    # For tracking daily outfit generation limits for free users
    outfit_generations_today = db.Column(db.Integer, nullable=False, default=0)
    last_generation_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)

    settings = db.Column(JSON, nullable=True)

    # User preferences for laundry thresholds
    laundry_preferences = db.Column(db.Text)  # JSON string of preferences
    
    # Relationships
    clothing_items = db.relationship('ClothingItem', backref='owner', lazy=True, cascade="all, delete-orphan")
    outfits = db.relationship('Outfit', backref='user', lazy=True, cascade="all, delete-orphan")
    trips = db.relationship('Trip', backref='traveler', lazy=True, cascade="all, delete-orphan")
    negative_prompts = db.relationship('NegativePrompt', backref='user', lazy=True, cascade="all, delete-orphan")

    def get_token(self, salt, expires_sec=3600):
        s = Serializer(current_app.config['SECRET_KEY'], salt=salt)
        return s.dumps({'user_id': self.id})

    @staticmethod
    def verify_token(token, salt, max_age=3600):
        s = Serializer(current_app.config['SECRET_KEY'], salt=salt)
        try:
            data = s.loads(token, max_age=max_age)
            user_id = data.get('user_id')
        except Exception:
            return None
        return User.query.get(user_id)
    
    def get_laundry_thresholds(self):
        """
        Returns the user's custom thresholds, falling back to system defaults.
        """
        # System-wide default thresholds
        default_thresholds = {
        # --- Tops ---
        't-shirt': 1,
        'tank-top': 1,
        'bodysuit': 1,
        'crop top': 1,
        'shirt': 2,
        'blouse': 2,
        'polo shirt': 2,
        'jumper': 3,
        'sweater': 4,
        'hoodie': 4,
        'vest': 6, # (e.g., sweater vest)

        # --- Bottoms ---
        'shorts': 3,
        'skirt': 3,
        'culottes': 3,
        'leggings': 2,
        'sweatpants / joggers': 3,
        'pants': 4,
        'trousers': 4,
        'jeans': 5,

        # --- One-Pieces ---
        'romper': 2,
        'jumpsuit': 2,
        'dress': 2,
        'overalls / dungarees': 4,

        # --- Outerwear ---
        'cardigan': 5,
        'windbreaker': 8,
        'jacket': 10,
        'blazer': 10,
        'vest': 10, # (e.g., puffer vest)
        'parka': 15,
        'trench coat': 15,
        'coat': 15,

        # --- Other Categories ---
        'shoes': 20,
        'accessories': 15,
        'workout': 1, # for specific workout clothes
        'underwear': 1,
        'socks': 1,
    }
        
        if self.settings and 'laundry_thresholds' in self.settings:
            user_thresholds = default_thresholds.copy()
            user_thresholds.update(self.settings['laundry_thresholds'])
            return user_thresholds
        
        return default_thresholds


class UserActivity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref=db.backref('activities', cascade="all, delete-orphan"))

class ClothingItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    style = db.Column(db.String(50))
    color = db.Column(db.String(30))
    season = db.Column(db.Text)
    mood_tags = db.Column(db.Text)
    brand_id = db.Column(db.Integer, db.ForeignKey('brand.id'), nullable=True)
    brand = db.relationship('Brand', backref='clothing_items')
    fit_id = db.Column(db.Integer, db.ForeignKey('fit.id'), nullable=True)
    fit = db.relationship('Fit', backref='clothing_items')
    pattern_id = db.Column(db.Integer, db.ForeignKey('pattern.id'), nullable=True)
    pattern = db.relationship('Pattern', backref='clothing_items')
    fabric_id = db.Column(db.Integer, db.ForeignKey('fabric.id'), nullable=True)
    fabric = db.relationship('Fabric', backref='clothing_items')
    condition = db.Column(db.String(20), default='good')
    is_clean = db.Column(db.Boolean, default=True)
    image_url = db.Column(db.String(255))
    custom_tags = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # NEW: Wear tracking fields
    wear_count = db.Column(db.Integer, default=0)
    wear_count_since_wash = db.Column(db.Integer, default=0)
    last_worn = db.Column(db.DateTime)
    last_washed = db.Column(db.DateTime)
    purchase_date = db.Column(db.DateTime)
    purchase_cost = db.Column(db.Float)
    
    # NEW: Laundry status
    laundry_status = db.Column(db.String(20), default='clean')  # clean, dirty, in_laundry, drying
    needs_washing = db.Column(db.Boolean, default=False)
    wash_urgency = db.Column(db.String(20), default='none')  # none, low, medium, high, urgent
    
    # NEW: Care instructions
    care_instructions = db.Column(db.Text)  # JSON string
    wash_temperature = db.Column(db.String(20))  # cold, warm, hot
    dry_clean_only = db.Column(db.Boolean, default=False)
    
    # NEW: Maintenance tracking
    needs_repair = db.Column(db.Boolean, default=False)
    repair_notes = db.Column(db.Text)
    retirement_candidate = db.Column(db.Boolean, default=False)

    # NEW: Content moderation fields
    status = db.Column(db.String(20), default='approved', nullable=False) # pending, approved, rejected
    reported_count = db.Column(db.Integer, default=0, nullable=False)
    
    def to_dict(self):
        def robust_json_load(data, default_value, is_list=True):
            if data is None:
                return default_value
            if isinstance(data, (list, dict)):
                return data
            if isinstance(data, str):
                if not data.strip():
                    return default_value
                try:
                    return json.loads(data)
                except json.JSONDecodeError:
                    if is_list:
                        # Handle legacy single string values like "casual" or "spring"
                        if data.lower() == 'all':
                            return ['spring', 'summer', 'fall', 'winter']
                        return [s.strip() for s in data.split(',') if s.strip()]
                    else:
                        # For dicts, we can't guess, so return default
                        return default_value
            return default_value

        return {
            'id': self.id,
            'name': self.name,
            'type': self.type,
            'style': self.style,
            'color': self.color,
            'seasons': robust_json_load(self.season, [], is_list=True),
            'fabric': self.fabric.name if self.fabric else None,
            'mood_tags': robust_json_load(self.mood_tags, [], is_list=True),
            'brand': self.brand.name if self.brand else None,
            'fit': self.fit.name if self.fit else None,
            'pattern': self.pattern.name if self.pattern else None,
            'condition': self.condition,
            'is_clean': self.is_clean,
            'image_url': self.image_url,
            'custom_tags': robust_json_load(self.custom_tags, [], is_list=True),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            
            # NEW: Wear tracking data
            'wear_count': self.wear_count or 0,
            'wear_count_since_wash': self.wear_count_since_wash or 0,
            'last_worn': self.last_worn.isoformat() if self.last_worn else None,
            'last_washed': self.last_washed.isoformat() if self.last_washed else None,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'purchase_cost': self.purchase_cost,
            
            # NEW: Laundry status
            'laundry_status': self.laundry_status or 'clean',
            'needs_washing': self.needs_washing or False,
            'wash_urgency': self.wash_urgency or 'none',
            
            # NEW: Care instructions
            'care_instructions': robust_json_load(self.care_instructions, {}, is_list=False),
            'wash_temperature': self.wash_temperature,
            'dry_clean_only': self.dry_clean_only or False,
            
            # NEW: Maintenance
            'needs_repair': self.needs_repair or False,
            'repair_notes': self.repair_notes,
            'retirement_candidate': self.retirement_candidate or False,
            
            # NEW: Calculated fields
            'days_since_wash': self.get_days_since_wash(),
            'cost_per_wear': self.get_cost_per_wear(),
            'wash_recommendation': self.get_wash_recommendation(),
            
            # NEW: Moderation data
            'status': self.status,
            'reported_count': self.reported_count,
            'owner': {
                'id': self.owner.id,
                'email': self.owner.email
            } if self.owner else None
        }
    
    def get_days_since_wash(self):
        if not self.last_washed:
            return None
        return (datetime.utcnow() - self.last_washed).days
    
    def get_cost_per_wear(self):
        if not self.purchase_cost or not self.wear_count or self.wear_count == 0:
            return None
        return round(self.purchase_cost / self.wear_count, 2)

    def get_laundry_thresholds(self):
        """
        Returns the user's custom thresholds, falling back to system defaults.
        """
        # System-wide default thresholds
        default_thresholds = {
        # --- Tops ---
        't-shirt': 1,
        'tank-top': 1,
        'bodysuit': 1,
        'crop top': 1,
        'shirt': 2,
        'blouse': 2,
        'polo shirt': 2,
        'jumper': 3,
        'sweater': 4,
        'hoodie': 4,
        'vest': 6, # (e.g., sweater vest)

        # --- Bottoms ---
        'shorts': 3,
        'skirt': 3,
        'culottes': 3,
        'leggings': 2,
        'sweatpants / joggers': 3,
        'pants': 4,
        'trousers': 4,
        'jeans': 5,

        # --- One-Pieces ---
        'romper': 2,
        'jumpsuit': 2,
        'dress': 2,
        'overalls / dungarees': 4,

        # --- Outerwear ---
        'cardigan': 5,
        'windbreaker': 8,
        'jacket': 10,
        'blazer': 10,
        'vest': 10, # (e.g., puffer vest)
        'parka': 15,
        'trench coat': 15,
        'coat': 15,

        # --- Other Categories ---
        'shoes': 20,
        'accessories': 15,
        'workout': 1, # for specific workout clothes
        'underwear': 1,
        'socks': 1,
    }
        
        # If the user has saved custom settings, merge them with the defaults.
        # The user's settings will override the defaults.
        if self.settings and 'laundry_thresholds' in self.settings:
            # Create a new dictionary starting with the defaults
            user_thresholds = default_thresholds.copy()
            # Update it with the user's custom values
            user_thresholds.update(self.settings['laundry_thresholds'])
            return user_thresholds
        
        # Otherwise, just return the system defaults
        return default_thresholds
    
    def get_wash_recommendation(self):
        """
        Get intelligent wash recommendation based on item type, wear count, fabric,
        and the owner's custom laundry thresholds.
        """
        
        if not self.owner:
            return 'none'
            
        thresholds = self.owner.get_laundry_thresholds()

        threshold = thresholds.get(self.type.lower(), 3)
      
        if self.fabric:
            fabric_lower = self.fabric.name.lower()
            if 'cotton' in fabric_lower and 'blend' not in fabric_lower:
                threshold = max(1, threshold - 1)
            elif 'wool' in fabric_lower:
                threshold = threshold + 2
            elif 'synthetic' in fabric_lower or 'polyester' in fabric_lower:
                threshold = max(1, threshold - 1)
        
        wear_count = self.wear_count_since_wash or 0
        
        if threshold <= 0:
            return 'none'

        wear_percentage = (float(wear_count) / threshold) * 100
        
        if wear_percentage >= 100:
            return 'urgent'
        elif wear_percentage >= 80:
            return 'high'
        elif wear_percentage >= 60:
            return 'medium'
        elif wear_percentage >= 40:
            return 'low'
        else:
            return 'none'

class Outfit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    weather = db.Column(db.String(100))
    mood = db.Column(db.String(50))
    date = db.Column(db.DateTime, default=datetime.utcnow)
    reason_text = db.Column(db.Text)
    
    # NEW: Outfit tracking
    was_actually_worn = db.Column(db.Boolean, default=True)  # Did they actually wear it?
    rating = db.Column(db.Integer)  # 1-5 star rating
    notes = db.Column(db.Text)  # User notes about the outfit
    
    # Many-to-many relationship with clothing items
    clothing_items = db.relationship('ClothingItem', secondary=outfit_items, lazy='subquery',
                                   backref=db.backref('outfits', lazy=True))
    
    # NEW: Store a snapshot of item details for historical accuracy
    items_snapshot = db.Column(JSON, nullable=True)

    def to_dict(self):
        return {
            'id': self.id,
            'weather': self.weather,
            'mood': self.mood,
            'date': self.date.isoformat(),
            'reason_text': self.reason_text,
            'was_actually_worn': self.was_actually_worn or True,
            'rating': self.rating,
            'notes': self.notes,
            'clothing_items': self.items_snapshot or [item.to_dict() for item in self.clothing_items]
        }

class Trip(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    destination = db.Column(db.String(150), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    trip_type = db.Column(db.String(50), nullable=True) # e.g., 'business', 'vacation', 'beach'
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'destination': self.destination,
            'start_date': self.start_date.isoformat(),
            'end_date': self.end_date.isoformat(),
            'trip_type': self.trip_type,
            'notes': self.notes,
            'duration_days': (self.end_date - self.start_date).days + 1,
            'packing_list': {
                'status': self.packing_list.status
            } if self.packing_list else None
        }

class PackingList(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trip.id'), nullable=False, unique=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='active', nullable=False) # active, completed
    reasoning = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    trip = db.relationship('Trip', backref=db.backref('packing_list', uselist=False, cascade="all, delete-orphan"))
    user = db.relationship('User', backref=db.backref('packing_lists', cascade="all, delete-orphan"))
    items = db.relationship('PackingListItem', backref='packing_list', lazy=True, cascade="all, delete-orphan")

    def to_dict(self):
        return {
            'id': self.id,
            'trip_id': self.trip_id,
            'status': self.status,
            'reasoning': self.reasoning,
            'created_at': self.created_at.isoformat(),
            'items': [item.to_dict() for item in self.items]
        }

class PackingListItem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    packing_list_id = db.Column(db.Integer, db.ForeignKey('packing_list.id'), nullable=False)
    clothing_item_id = db.Column(db.Integer, db.ForeignKey('clothing_item.id'), nullable=True) # Can be null for non-wardrobe items
    item_name = db.Column(db.String(100), nullable=False) # e.g., "Socks" or "Passport"
    quantity = db.Column(db.Integer, default=1, nullable=False)
    is_packed = db.Column(db.Boolean, default=False, nullable=False)
    
    clothing_item = db.relationship('ClothingItem')

    def to_dict(self):
        return {
            'id': self.id,
            'item_name': self.item_name,
            'quantity': self.quantity,
            'is_packed': self.is_packed,
            'clothing_item_id': self.clothing_item_id,
            'clothing_item': self.clothing_item.to_dict() if self.clothing_item else None
        }

class PackingListFeedback(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    packing_list_id = db.Column(db.Integer, db.ForeignKey('packing_list.id'), nullable=False, unique=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=True) # e.g., 1-5
    comments = db.Column(db.Text, nullable=True)
    unused_items = db.Column(JSON, nullable=True) # Store as a JSON array of item IDs
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    packing_list = db.relationship('PackingList', backref=db.backref('feedback', uselist=False, cascade="all, delete-orphan"))
    user = db.relationship('User', backref=db.backref('packing_list_feedback', cascade="all, delete-orphan"))

    def to_dict(self):
        return {
            'id': self.id,
            'packing_list_id': self.packing_list_id,
            'rating': self.rating,
            'comments': self.comments,
            'unused_items': self.unused_items or [],
            'created_at': self.created_at.isoformat()
        }

class UserEssentialPreference(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    item_type = db.Column(db.String(50), nullable=False) # e.g., 'socks', 'underwear'
    quantity = db.Column(db.Integer, default=1, nullable=False)

    user = db.relationship('User', backref=db.backref('essential_preferences', cascade="all, delete-orphan"))
    __table_args__ = (db.UniqueConstraint('user_id', 'item_type', name='_user_item_uc'),)

    def to_dict(self):
        return {
            'id': self.id,
            'item_type': self.item_type,
            'quantity': self.quantity
        }



class AdminAction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    target_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    action_type = db.Column(db.String(50), nullable=False) # e.g., 'ban_user', 'suspend_user', 'delete_item'
    details = db.Column(db.Text, nullable=True) # e.g., reason for ban, duration of suspension
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    admin = db.relationship('User', foreign_keys=[admin_id], backref='admin_actions')
    target_user = db.relationship('User', foreign_keys=[target_user_id], backref='targeted_actions')

    def to_dict(self):
        return {
            'id': self.id,
            'admin_id': self.admin_id,
            'admin_email': self.admin.email,
            'target_user_id': self.target_user_id,
            'target_user_email': self.target_user.email if self.target_user else None,
            'action_type': self.action_type,
            'details': self.details,
            'created_at': self.created_at.isoformat()
        }

class NegativePrompt(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    prompt_text = db.Column(db.String(512), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'prompt_text': self.prompt_text,
            'created_at': self.created_at.isoformat()
        }

class Brand(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    is_approved = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.Index('ix_brand_name', 'name'),)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat()
        }

class Fit(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    is_approved = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.Index('ix_fit_name', 'name'),)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat()
        }

class Pattern(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    is_approved = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.Index('ix_pattern_name', 'name'),)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat()
        }

class Fabric(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    is_approved = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    __table_args__ = (db.Index('ix_fabric_name', 'name'),)

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'is_approved': self.is_approved,
            'created_at': self.created_at.isoformat()
        }