from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Budget

budgets_bp = Blueprint('budgets', __name__)

@budgets_bp.route('/', methods=['POST'])
@jwt_required()
def set_budget():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('category') or not data.get('amount') or not data.get('month') or not data.get('year'):
        return jsonify({'message': 'Missing required fields'}), 400
        
    budget = Budget.query.filter_by(user_id=user_id, category=data['category'], month=int(data['month']), year=int(data['year'])).first()
    
    if budget:
        budget.amount = float(data['amount'])
    else:
        budget = Budget(
            user_id=user_id,
            category=data['category'],
            amount=float(data['amount']),
            month=int(data['month']),
            year=int(data['year'])
        )
        db.session.add(budget)
        
    db.session.commit()
    return jsonify({'message': 'Budget set successfully'}), 200

@budgets_bp.route('/', methods=['GET'])
@jwt_required()
def get_budgets():
    user_id = int(get_jwt_identity())
    month = request.args.get('month', type=int)
    year = request.args.get('year', type=int)
    
    query = Budget.query.filter_by(user_id=user_id)
    if month:
        query = query.filter_by(month=month)
    if year:
        query = query.filter_by(year=year)
        
    budgets = query.all()
    return jsonify([{
        'id': b.id,
        'category': b.category,
        'amount': b.amount,
        'month': b.month,
        'year': b.year
    } for b in budgets]), 200
