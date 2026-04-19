def generate_savings_tips(salary, expenses_by_category, total_spent):
    tips = []
    
    if salary <= 0:
        return ["Please set your monthly salary to receive personalized AI savings insights!"]
        
    savings = salary - total_spent
    savings_rate = (savings / salary) * 100 if salary > 0 else 0
    
    if savings_rate < 0:
        tips.append("⚠️ CRITICAL: You are spending more than you earn! Immediate budget cuts are required.")
    elif savings_rate < 20:
        tips.append(f"💡 Try to aim for the 50/30/20 rule. Your current savings rate is only {savings_rate:.1f}%.")
    else:
        tips.append(f"🎉 Great job! You are saving {savings_rate:.1f}% of your income. Consider investing the surplus.")
        
    # Analyze Categories
    for cat, spent in expenses_by_category.items():
        percent_of_income = (spent / salary) * 100
        
        if cat == "Food" and percent_of_income > 15:
            tips.append(f"🍔 You spent {percent_of_income:.1f}% of your income on Food. Try meal prepping to save an estimated 5% ($^{(salary * 0.05):.2f}) this month.")
        elif cat == "Travel" and percent_of_income > 10:
            tips.append(f"🚗 Travel is consuming {percent_of_income:.1f}% of your budget. Consider public transit or carpooling.")
        elif cat == "Shopping" and percent_of_income > 10:
            tips.append(f"🛍️ High shopping expenses ({percent_of_income:.1f}%). Implement a 48-hour wait rule before making non-essential purchases.")
        elif cat == "Entertainment" and percent_of_income > 10:
            tips.append(f"🎬 Entertainment costs are high. Look for free community events or cancel unused subscriptions.")
            
    if not tips:
        tips.append("Your spending looks well-balanced across categories!")
        
    return tips
