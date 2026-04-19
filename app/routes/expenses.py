from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Expense

from datetime import datetime

expenses_bp = Blueprint('expenses', __name__)

@expenses_bp.route('/', methods=['POST'])
@jwt_required()
def add_expense():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get('amount'):
        return jsonify({'message': 'Amount is required'}), 400
        
    category = data.get('category')
    if not category:
        return jsonify({'message': 'Category is required'}), 400
        
    expense_date = datetime.utcnow().date()
    if data.get('date'):
        try:
            expense_date = datetime.strptime(data.get('date'), '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'message': 'Invalid date format, use YYYY-MM-DD'}), 400
            
    expense = Expense(
        user_id=user_id,
        amount=float(data['amount']),
        category=category,
        date=expense_date,
        description=data.get('description', '')
    )
    db.session.add(expense)
    db.session.commit()
    
    return jsonify({'message': 'Expense added', 'expense_id': expense.id, 'category': category}), 201

@expenses_bp.route('/', methods=['GET'])
@jwt_required()
def get_expenses():
    user_id = int(get_jwt_identity())
    category = request.args.get('category')
    keyword = request.args.get('keyword')
    
    query = Expense.query.filter_by(user_id=user_id)
    
    if category:
        query = query.filter_by(category=category)
    if keyword:
        query = query.filter(Expense.description.ilike(f'%{keyword}%'))
        
    expenses = query.all()
    return jsonify([{
        'id': e.id,
        'amount': e.amount,
        'category': e.category,
        'date': e.date.strftime('%Y-%m-%d'),
        'description': e.description
    } for e in expenses]), 200

@expenses_bp.route('/<int:id>', methods=['PUT', 'DELETE'])
@jwt_required()
def manage_expense(id):
    user_id = int(get_jwt_identity())
    expense = Expense.query.filter_by(id=id, user_id=user_id).first()
    
    if not expense:
        return jsonify({'message': 'Expense not found'}), 404
        
    if request.method == 'DELETE':
        db.session.delete(expense)
        db.session.commit()
        return jsonify({'message': 'Expense deleted'}), 200
        
    data = request.get_json()
    if 'amount' in data:
        expense.amount = float(data['amount'])
    if 'category' in data:
        expense.category = data['category']
    if 'description' in data:
        expense.description = data['description']
    if 'date' in data:
        try:
            expense.date = datetime.strptime(data['date'], '%Y-%m-%d').date()
        except ValueError:
            return jsonify({'message': 'Invalid date format, use YYYY-MM-DD'}), 400
            
    db.session.commit()
    return jsonify({'message': 'Expense updated'}), 200
