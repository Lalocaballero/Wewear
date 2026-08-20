from flask import Blueprint, jsonify, request
from models import Fit, Pattern, Fabric
from sqlalchemy import func

attributes_bp = Blueprint('attributes', __name__)

@attributes_bp.route('/api/fits', methods=['GET'])
def get_fits():
    """
    Fetches approved fits. Can be filtered by a query string 'q'.
    """
    query = request.args.get('q', '')
    
    fit_query = Fit.query.filter_by(is_approved=True)
    
    if query:
        fit_query = fit_query.filter(Fit.name.ilike(f'%{query}%'))
        
    fits = fit_query.order_by(Fit.name).limit(20).all()
    
    return jsonify([fit.name for fit in fits])

@attributes_bp.route('/api/patterns', methods=['GET'])
def get_patterns():
    """
    Fetches approved patterns. Can be filtered by a query string 'q'.
    """
    query = request.args.get('q', '')
    
    pattern_query = Pattern.query.filter_by(is_approved=True)
    
    if query:
        pattern_query = pattern_query.filter(Pattern.name.ilike(f'%{query}%'))
        
    patterns = pattern_query.order_by(Pattern.name).limit(20).all()
    
    return jsonify([pattern.name for pattern in patterns])

@attributes_bp.route('/api/fabrics', methods=['GET'])
def get_fabrics():
    """
    Fetches approved fabrics. Can be filtered by a query string 'q'.
    """
    query = request.args.get('q', '')
    
    fabric_query = Fabric.query.filter_by(is_approved=True)
    
    if query:
        fabric_query = fabric_query.filter(Fabric.name.ilike(f'%{query}%'))
        
    fabrics = fabric_query.order_by(Fabric.name).limit(20).all()
    
    return jsonify([fabric.name for fabric in fabrics])