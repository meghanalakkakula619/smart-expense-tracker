document.addEventListener('DOMContentLoaded', () => {
    // Force login on every refresh
    localStorage.removeItem('token');
    let token = null;
    let isLoginMode = true;
    let categoryChartInstance = null;

    // Elements
    const authContainer = document.getElementById('auth-container');
    const dashboardContainer = document.getElementById('dashboard-container');
    const authForm = document.getElementById('auth-form');
    const emailInput = document.getElementById('email');
    const authSubmit = document.getElementById('auth-submit');
    const tabLogin = document.getElementById('tab-login');
    const tabRegister = document.getElementById('tab-register');
    const errorText = document.getElementById('auth-error');
    
    // Auto-login removed per user request

    // --- UI Logic ---
    tabLogin.addEventListener('click', () => {
        isLoginMode = true;
        tabLogin.classList.add('active');
        tabRegister.classList.remove('active');
        emailInput.classList.add('hidden');
        emailInput.removeAttribute('required');
        authSubmit.textContent = 'Login';
        errorText.textContent = '';
    });

    tabRegister.addEventListener('click', () => {
        isLoginMode = false;
        tabRegister.classList.add('active');
        tabLogin.classList.remove('active');
        emailInput.classList.remove('hidden');
        emailInput.setAttribute('required', 'true');
        authSubmit.textContent = 'Register';
        errorText.textContent = '';
    });

    document.getElementById('btn-logout').addEventListener('click', () => {
        localStorage.removeItem('token');
        token = null;
        dashboardContainer.classList.add('hidden');
        authContainer.classList.remove('hidden');
    });

    // --- API Logic ---
    authForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('username').value;
        const password = document.getElementById('password').value;
        const email = emailInput.value;

        const endpoint = isLoginMode ? '/api/auth/login' : '/api/auth/register';
        const body = isLoginMode ? { username, password } : { username, email, password };

        try {
            const res = await fetch(endpoint, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(body)
            });
            const data = await res.json();

            if (!res.ok) throw new Error(data.message || 'Error occurred');

            if (isLoginMode) {
                token = data.access_token;
                localStorage.setItem('token', token);
                document.getElementById('user-display').textContent = username;
                showDashboard();
            } else {
                tabLogin.click();
                errorText.textContent = 'Registration successful. Please login.';
                errorText.style.color = 'var(--success)';
            }
        } catch (err) {
            errorText.textContent = err.message;
            errorText.style.color = 'var(--error)';
        }
    });

    document.getElementById('expense-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const amount = document.getElementById('exp-amount').value;
        const description = document.getElementById('exp-desc').value;
        const category = document.getElementById('exp-category').value;

        try {
            const res = await fetch('/api/expenses/', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ amount, description, category })
            });
            
            if (res.ok) {
                document.getElementById('expense-form').reset();
                loadDashboardData();
            } else {
                if (res.status === 401 || res.status === 404) document.getElementById('btn-logout').click();
                else {
                    const data = await res.json();
                    alert('Error: ' + (data.message || 'Failed to add expense.'));
                }
            }
        } catch (err) {
            console.error(err);
        }
    });

    document.getElementById('btn-salary').addEventListener('click', async () => {
        const salary = document.getElementById('inp-salary').value;
        if (!salary) return;

        try {
            const res = await fetch('/api/auth/salary', {
                method: 'POST',
                headers: { 
                    'Content-Type': 'application/json',
                    'Authorization': `Bearer ${token}`
                },
                body: JSON.stringify({ salary })
            });
            if (res.ok) {
                alert('Salary saved successfully!');
                loadDashboardData();
            } else {
                if (res.status === 401 || res.status === 404) document.getElementById('btn-logout').click();
                else {
                    const data = await res.json();
                    alert('Error: ' + (data.message || 'Failed to update salary.'));
                }
            }
        } catch (err) {
            console.error(err);
        }
    });

    document.getElementById('btn-edit-salary').addEventListener('click', () => {
        document.getElementById('salary-view').style.display = 'none';
        document.getElementById('salary-edit').style.display = 'flex';
    });

    document.getElementById('btn-csv').addEventListener('click', () => downloadReport('csv'));
    document.getElementById('btn-pdf').addEventListener('click', () => downloadReport('pdf'));

    // --- Helper Functions ---
    function showDashboard() {
        authContainer.classList.add('hidden');
        dashboardContainer.classList.remove('hidden');
        loadDashboardData();
    }

    async function loadDashboardData() {
        // Fetch Expenses
        const expRes = await fetch('/api/expenses/', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        
        if (expRes.status === 401 || expRes.status === 404) {
            document.getElementById('btn-logout').click();
            return;
        }
        
        const expenses = await expRes.json();
        
        const listEl = document.getElementById('expense-list');
        listEl.innerHTML = '';
        
        expenses.reverse().forEach(e => {
            listEl.innerHTML += `
                <div class="expense-item">
                    <div class="expense-info">
                        <strong>${e.description || 'No Description'}</strong>
                        <span>${e.date}</span>
                        <div class="tag">${e.category}</div>
                    </div>
                    <div style="display:flex; align-items:center;">
                        <div class="expense-amount">$${e.amount.toFixed(2)}</div>
                        <button class="btn-delete" onclick="deleteExpense(${e.id})">❌</button>
                    </div>
                </div>
            `;
        });

        // Fetch Analytics
        const statRes = await fetch('/api/analytics/summary', {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        const stats = await statRes.json();

        document.getElementById('total-spent').textContent = `$${stats.total_spent.toFixed(2)}`;
        document.getElementById('total-savings').textContent = `$${stats.total_savings.toFixed(2)}`;
        
        if (stats.monthly_salary > 0) {
            document.getElementById('display-salary').textContent = `$${stats.monthly_salary.toFixed(2)}`;
            document.getElementById('salary-view').style.display = 'flex';
            document.getElementById('salary-edit').style.display = 'none';
            document.getElementById('inp-salary').value = stats.monthly_salary;
        } else {
            document.getElementById('salary-view').style.display = 'none';
            document.getElementById('salary-edit').style.display = 'flex';
            document.getElementById('inp-salary').value = '';
        }
        
        let topCat = '-';
        let maxSpent = 0;
        let analyticsHTML = '';

        for (const [cat, spent] of Object.entries(stats.by_category)) {
            if (spent > maxSpent) {
                maxSpent = spent;
                topCat = cat;
            }
            analyticsHTML += `
                <div class="analytics-item">
                    <strong>${cat}</strong>
                    <span>$${spent.toFixed(2)}</span>
                </div>
            `;
        }
        
        document.getElementById('top-category').textContent = topCat;
        document.getElementById('analytics-list').innerHTML = analyticsHTML || '<p class="hint">No data yet.</p>';

        // Render Advanced Chart.js Donut Chart
        const ctx = document.getElementById('categoryChart').getContext('2d');
        const chartLabels = Object.keys(stats.by_category);
        const chartData = Object.values(stats.by_category);
        
        if (categoryChartInstance) {
            categoryChartInstance.destroy();
        }
        
        if (chartData.length > 0) {
            categoryChartInstance = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: chartLabels,
                    datasets: [{
                        data: chartData,
                        backgroundColor: ['#3b82f6', '#8b5cf6', '#10b981', '#ef4444', '#f59e0b', '#ec4899', '#14b8a6'],
                        borderWidth: 0,
                        hoverOffset: 10
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    cutout: '70%',
                    plugins: {
                        legend: { position: 'right', labels: { color: '#94a3b8', font: { family: 'Outfit' } } }
                    }
                }
            });
        }

        // Render AI Insights
        const aiListEl = document.getElementById('ai-list');
        aiListEl.innerHTML = '';
        if (stats.ai_insights && stats.ai_insights.length > 0) {
            stats.ai_insights.forEach(tip => {
                aiListEl.innerHTML += `
                    <div class="ai-tip">
                        ${tip}
                    </div>
                `;
            });
        }
    }

    // Attach to window so onclick works
    window.deleteExpense = async function(id) {
        if(!confirm('Delete this expense?')) return;
        try {
            const res = await fetch(`/api/expenses/${id}`, {
                method: 'DELETE',
                headers: { 'Authorization': `Bearer ${token}` }
            });
            if(res.ok) {
                loadDashboardData();
            }
        } catch(err) {
            console.error(err);
        }
    }

    function downloadReport(type) {
        fetch(`/api/export/${type}`, {
            headers: { 'Authorization': `Bearer ${token}` }
        })
        .then(res => res.blob())
        .then(blob => {
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `smart_report.${type}`;
            document.body.appendChild(a);
            a.click();
            a.remove();
        });
    }
});
