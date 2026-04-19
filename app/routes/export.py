from flask import Blueprint, jsonify, send_file
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import Expense, User
from app.services.ai_suggestions import generate_savings_tips
import csv
import os
from fpdf import FPDF
from datetime import datetime

export_bp = Blueprint('export', __name__)

@export_bp.route('/csv', methods=['GET'])
@jwt_required()
def export_csv():
    user_id = int(get_jwt_identity())
    expenses = Expense.query.filter_by(user_id=user_id).all()
    
    filename = f"expenses_{user_id}_{datetime.now().strftime('%Y%m%d')}.csv"
    filepath = os.path.join('/tmp', filename) if os.name != 'nt' else os.path.join(os.environ.get('TEMP', '.'), filename)
    
    with open(filepath, 'w', newline='') as csvfile:
        fieldnames = ['Date', 'Category', 'Amount', 'Description']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        
        writer.writeheader()
        for e in expenses:
            writer.writerow({
                'Date': e.date.strftime('%Y-%m-%d'),
                'Category': e.category,
                'Amount': e.amount,
                'Description': e.description
            })
            
    return send_file(filepath, as_attachment=True, download_name=filename, mimetype='text/csv')

@export_bp.route('/pdf', methods=['GET'])
@jwt_required()
def export_pdf():
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    expenses = Expense.query.filter_by(user_id=user_id).all()
    
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    pdf.cell(200, 10, txt=f"Smart Expense Report for {user.username}", ln=1, align='C')
    pdf.ln(5)
    
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(40, 10, 'Date', 1)
    pdf.cell(40, 10, 'Category', 1)
    pdf.cell(40, 10, 'Amount', 1)
    pdf.cell(70, 10, 'Description', 1)
    pdf.ln()
    
    pdf.set_font("Arial", '', 10)
    total = 0
    expenses_by_category = {}
    for e in expenses:
        pdf.cell(40, 10, e.date.strftime('%Y-%m-%d'), 1)
        pdf.cell(40, 10, e.category, 1)
        pdf.cell(40, 10, f"${e.amount:.2f}", 1)
        pdf.cell(70, 10, e.description[:30] if e.description else '', 1)
        pdf.ln()
        total += e.amount
        expenses_by_category[e.category] = expenses_by_category.get(e.category, 0) + e.amount
        
    pdf.ln(5)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(200, 10, txt=f"Total Expenses: ${total:.2f}", ln=1)
    
    if user.monthly_salary > 0:
        pdf.cell(200, 10, txt=f"Monthly Salary: ${user.monthly_salary:.2f}", ln=1)
        pdf.cell(200, 10, txt=f"Total Savings: ${(user.monthly_salary - total):.2f}", ln=1)
        
        pdf.ln(5)
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(200, 10, txt="Smart AI Insights", ln=1)
        pdf.set_font("Arial", '', 10)
        tips = generate_savings_tips(user.monthly_salary, expenses_by_category, total)
        for tip in tips:
            # Handle unicode manually by converting to simple ascii equivalents if needed for fpdf
            safe_tip = tip.replace('⚠️', '[!]').replace('💡', '[Tip]').replace('🎉', '[Yay]').replace('🍔', '[Food]').replace('🚗', '[Travel]').replace('🛍️', '[Shop]').replace('🎬', '[Ent]')
            pdf.multi_cell(0, 10, txt=f"- {safe_tip}")
    
    filename = f"expenses_{user_id}_{datetime.now().strftime('%Y%m%d')}.pdf"
    filepath = os.path.join('/tmp', filename) if os.name != 'nt' else os.path.join(os.environ.get('TEMP', '.'), filename)
    pdf.output(filepath)
    
    return send_file(filepath, as_attachment=True, download_name=filename, mimetype='application/pdf')
