from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models import Expense, Budget, User
from app.services.ai_suggestions import generate_savings_tips
from sqlalchemy import func

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/summary', methods=['GET'])
@jwt_required()
def get_summary():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    
    # Calculate total expenses per category
    category_totals = db.session.query(
        Expense.category, func.sum(Expense.amount).label('total')
    ).filter_by(user_id=user_id).group_by(Expense.category).all()
    
    expenses_by_category = {cat: total for cat, total in category_totals}
    total_spent = sum(expenses_by_category.values())
    
    # Get current month budgets
    import datetime
    now = datetime.datetime.utcnow()
    budgets = Budget.query.filter_by(user_id=user_id, month=now.month, year=now.year).all()
    
    budget_status = []
    for b in budgets:
        spent = expenses_by_category.get(b.category, 0)
        budget_status.append({
            'category': b.category,
            'budget_amount': b.amount,
            'spent_amount': spent,
            'remaining': b.amount - spent,
            'exceeded': spent > b.amount
        })
        
    # AI Suggestions
    ai_tips = generate_savings_tips(user.monthly_salary, expenses_by_category, total_spent)
        
    return jsonify({
        'monthly_salary': user.monthly_salary,
        'total_spent': total_spent,
        'total_savings': user.monthly_salary - total_spent if user.monthly_salary > 0 else 0,
        'by_category': expenses_by_category,
        'budget_status': budget_status,
        'ai_insights': ai_tips
    }), 200
