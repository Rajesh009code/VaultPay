from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
import hashlib
from datetime import datetime
import random
import string

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Database Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vaultpay.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ========== MODELS ==========
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    full_name = db.Column(db.String(100), default='')
    phone = db.Column(db.String(20), default='')
    bank_balance = db.Column(db.Float, default=5000.0)
    blockchain_balance = db.Column(db.Float, default=100.0)
    upi_id = db.Column(db.String(50), unique=True)
    wallet_address = db.Column(db.String(100), unique=True)
    is_verified = db.Column(db.Boolean, default=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bank_name = db.Column(db.String(100), default='')
    bank_account = db.Column(db.String(50), default='')
    bank_ifsc = db.Column(db.String(20), default='')
    account_holder = db.Column(db.String(100), default='')
    bank_added = db.Column(db.Boolean, default=False)

class Admin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    email = db.Column(db.String(120), nullable=True)

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    type = db.Column(db.String(50), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    recipient = db.Column(db.String(200), default='')
    tx_hash = db.Column(db.String(100), unique=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.String(20), default='Completed')
    
    user = db.relationship('User', backref='transactions')

# ========== HELPER FUNCTIONS ==========
def generate_wallet_address():
    return '0x' + ''.join(random.choices(string.hexdigits.lower(), k=40))

def generate_upi_id(username):
    return f"{username.lower()}@vaultpay"

def add_column_if_not_exists(table_name, column_name, column_type):
    try:
        with db.engine.connect() as conn:
            result = conn.execute(db.text(f"PRAGMA table_info({table_name})"))
            columns = [row[1] for row in result]
            if column_name not in columns:
                conn.execute(db.text(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_type}"))
                conn.commit()
                print(f"Added column {column_name} to {table_name}")
    except Exception as e:
        print(f"Error adding column {column_name}: {e}")

# ========== DATABASE INITIALIZATION ==========
def init_db():
    db.create_all()
    
    # Add missing columns
    add_column_if_not_exists('user', 'account_holder', 'VARCHAR(100)')
    add_column_if_not_exists('user', 'bank_added', 'BOOLEAN')
    add_column_if_not_exists('user', 'bank_name', 'VARCHAR(100)')
    add_column_if_not_exists('user', 'bank_account', 'VARCHAR(50)')
    add_column_if_not_exists('user', 'bank_ifsc', 'VARCHAR(20)')
    add_column_if_not_exists('user', 'full_name', 'VARCHAR(100)')
    add_column_if_not_exists('user', 'phone', 'VARCHAR(20)')
    add_column_if_not_exists('user', 'is_admin', 'BOOLEAN')
    add_column_if_not_exists('admin', 'email', 'VARCHAR(120)')
    
    # Create admin in Admin table
    if not Admin.query.filter_by(username='admin').first():
        admin = Admin(username='admin', password=generate_password_hash('admin123'), email='admin@vaultpay.com')
        db.session.add(admin)
        db.session.commit()
        print("Admin created")
    
    # Create admin user in User table
    if not User.query.filter_by(username='admin').first():
        admin_user = User(
            username='admin', email='admin@vaultpay.com', password=generate_password_hash('admin123'),
            full_name='System Administrator', phone='9999999999', upi_id=generate_upi_id('admin'),
            wallet_address=generate_wallet_address(), bank_balance=1000000, blockchain_balance=50000,
            is_verified=True, is_admin=True, bank_added=True, bank_name='Reserve Bank',
            bank_account='ADMIN001', bank_ifsc='RBIS0000001', account_holder='System Admin'
        )
        db.session.add(admin_user)
        db.session.commit()
        print("Admin user created")
    
    # Create demo user
    if not User.query.filter_by(username='demo').first():
        demo_user = User(
            username='demo', email='demo@vaultpay.com', password=generate_password_hash('demo123'),
            full_name='Demo User', phone='9876543210', upi_id=generate_upi_id('demo'),
            wallet_address=generate_wallet_address(), bank_balance=25000, blockchain_balance=500,
            is_verified=True, bank_added=True, bank_name='State Bank of India',
            bank_account='SBI123456789', bank_ifsc='SBIN0012345', account_holder='Demo User'
        )
        db.session.add(demo_user)
        db.session.commit()
        print("Demo user created")
        
        # Sample transactions for demo user
        demo_user_obj = User.query.filter_by(username='demo').first()
        sample_txs = [
            Transaction(user_id=demo_user_obj.id, type='Bank to Blockchain', amount=500, recipient='Self', tx_hash=hashlib.sha256(b"tx1").hexdigest(), timestamp=datetime(2024, 1, 15, 10, 30)),
            Transaction(user_id=demo_user_obj.id, type='UPI Transfer', amount=250, recipient='john@paytm', tx_hash=hashlib.sha256(b"tx2").hexdigest(), timestamp=datetime(2024, 1, 20, 14, 45)),
            Transaction(user_id=demo_user_obj.id, type='Blockchain to Bank', amount=100, recipient='Self', tx_hash=hashlib.sha256(b"tx3").hexdigest(), timestamp=datetime(2024, 1, 25, 9, 15)),
            Transaction(user_id=demo_user_obj.id, type='Crypto Transfer', amount=75, recipient='0x742d35Cc6634C0532925a3b', tx_hash=hashlib.sha256(b"tx4").hexdigest(), timestamp=datetime(2024, 2, 1, 16, 20)),
        ]
        for tx in sample_txs:
            db.session.add(tx)
        db.session.commit()
        print("Sample transactions created")

# ========== PUBLIC ROUTES ==========
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/features')
def features():
    return render_template('features.html')

@app.route('/security')
def security():
    return render_template('security.html')

@app.route('/support')
def support():
    return render_template('support.html')

# ========== AUTH ROUTES ==========
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        full_name = request.form.get('full_name', '')
        phone = request.form.get('phone', '')
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists!', 'danger')
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash('Email already registered!', 'danger')
            return redirect(url_for('register'))
        
        new_user = User(
            username=username, email=email, password=generate_password_hash(password),
            full_name=full_name, phone=phone, upi_id=generate_upi_id(username),
            wallet_address=generate_wallet_address(), bank_balance=5000, blockchain_balance=100,
            account_holder=full_name or username, bank_added=False
        )
        try:
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('login'))
        except:
            flash('Registration failed!', 'danger')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            if not user.bank_added:
                flash('Please add your bank details!', 'info')
                return redirect(url_for('add_bank'))
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Invalid credentials!', 'danger')
    return render_template('login.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin = Admin.query.filter_by(username=request.form['username']).first()
        if admin and check_password_hash(admin.password, request.form['password']):
            session['admin_id'] = admin.id
            session['admin_username'] = admin.username
            session['is_admin'] = True
            flash('Admin access granted.', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials!', 'danger')
    return render_template('admin_login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out.', 'info')
    return redirect(url_for('index'))

# ========== USER DASHBOARD ROUTES ==========
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    transactions = Transaction.query.filter_by(user_id=user.id).order_by(Transaction.timestamp.desc()).limit(5).all()
    return render_template('dashboard.html', user=user, transactions=transactions)

@app.route('/transactions')
def transactions_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    transactions = Transaction.query.filter_by(user_id=user.id).order_by(Transaction.timestamp.desc()).all()
    return render_template('transactions.html', user=user, transactions=transactions)

@app.route('/money')
def money_page():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('money.html', user=user)

@app.route('/profile', methods=['GET', 'POST'])
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        user.full_name = request.form.get('full_name', user.full_name)
        user.email = request.form.get('email', user.email)
        user.phone = request.form.get('phone', user.phone)
        new_password = request.form.get('new_password')
        if new_password and len(new_password) >= 4:
            user.password = generate_password_hash(new_password)
        try:
            db.session.commit()
            flash('Profile updated successfully!', 'success')
        except:
            flash('Error updating profile!', 'danger')
        return redirect(url_for('profile'))
    return render_template('profile.html', user=user)

@app.route('/add_bank', methods=['GET', 'POST'])
def add_bank():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    if request.method == 'POST':
        user.bank_name = request.form.get('bank_name')
        user.bank_account = request.form.get('bank_account')
        user.bank_ifsc = request.form.get('bank_ifsc')
        user.account_holder = request.form.get('account_holder')
        user.bank_added = True
        db.session.commit()
        flash('Bank details added successfully!', 'success')
        return redirect(url_for('dashboard'))
    return render_template('add_bank.html', user=user)

@app.route('/update_bank', methods=['POST'])
def update_bank():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    user.bank_name = request.form.get('bank_name', user.bank_name)
    user.bank_account = request.form.get('bank_account', user.bank_account)
    user.bank_ifsc = request.form.get('bank_ifsc', user.bank_ifsc)
    user.account_holder = request.form.get('account_holder', user.account_holder)
    user.bank_added = True
    db.session.commit()
    flash('Bank details updated!', 'success')
    return redirect(url_for('dashboard'))

# ========== TRANSACTION ROUTES ==========
@app.route('/transfer', methods=['POST'])
def transfer():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    transfer_type = request.form['type']
    amount = float(request.form['amount'])
    recipient = request.form.get('recipient', '')
    
    if amount <= 0:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': 'Invalid amount!'})
        flash('Invalid amount!', 'danger')
        return redirect(url_for('transactions_page'))
    
    success, tx_type = False, ""
    
    if transfer_type == 'bank_to_bc' and user.bank_balance >= amount:
        user.bank_balance -= amount
        user.blockchain_balance += amount
        success, tx_type = True, "Bank to Blockchain"
    elif transfer_type == 'bc_to_bank' and user.blockchain_balance >= amount:
        user.blockchain_balance -= amount
        user.bank_balance += amount
        success, tx_type = True, "Blockchain to Bank"
    elif transfer_type == 'send_upi' and user.bank_balance >= amount:
        user.bank_balance -= amount
        success, tx_type = True, f"UPI Transfer to {recipient}"
    elif transfer_type == 'send_crypto' and user.blockchain_balance >= amount:
        user.blockchain_balance -= amount
        success, tx_type = True, f"Crypto Transfer to {recipient}"
    
    if success:
        tx_hash = hashlib.sha256(f"{user.id}{transfer_type}{amount}{datetime.utcnow()}{recipient}".encode()).hexdigest()
        new_tx = Transaction(user_id=user.id, type=tx_type, amount=amount, recipient=recipient, tx_hash=tx_hash)
        db.session.add(new_tx)
        db.session.commit()
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': True, 'amount': amount, 'recipient': recipient or 'Self Transfer', 'tx_hash': tx_hash[:16] + '...'})
        flash('Transaction completed successfully!', 'success')
    else:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': 'Insufficient balance!'})
        flash('Insufficient balance!', 'danger')
    
    return redirect(url_for('transactions_page'))

@app.route('/update_balance', methods=['POST'])
def update_balance():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user = User.query.get(session['user_id'])
    action = request.form['action']
    amount = float(request.form['amount'])
    
    if amount <= 0:
        flash('Invalid amount!', 'danger')
    elif action == 'add':
        user.bank_balance += amount
        flash(f'Added ₹{amount:,.2f}!', 'success')
    elif action == 'decrease' and user.bank_balance >= amount:
        user.bank_balance -= amount
        flash(f'Withdrew ₹{amount:,.2f}!', 'success')
    else:
        flash('Insufficient balance!', 'danger')
    
    db.session.commit()
    return redirect(url_for('money_page'))

@app.route('/verify_kyc')
def verify_kyc():
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        user.is_verified = True
        db.session.commit()
        flash('KYC Verified Successfully!', 'success')
    return redirect(url_for('dashboard'))

# ========== ADMIN ROUTES ==========
@app.route('/admin_dashboard')
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    users = User.query.all()
    transactions = Transaction.query.all()
    total_volume = sum(tx.amount for tx in transactions)
    return render_template('admin_dashboard.html', users=users, transactions=transactions, total_volume=total_volume)

@app.route('/admin/delete_user/<int:user_id>')
def admin_delete_user(user_id):
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    user = User.query.get(user_id)
    if user and user.username != 'admin':
        db.session.delete(user)
        db.session.commit()
        flash(f'User {user.username} deleted.', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/verify_user/<int:user_id>')
def admin_verify_user(user_id):
    if not session.get('is_admin'):
        return redirect(url_for('admin_login'))
    user = User.query.get(user_id)
    if user:
        user.is_verified = True
        db.session.commit()
        flash(f'User {user.username} verified.', 'success')
    return redirect(url_for('admin_dashboard'))

# ========== API ROUTES ==========
@app.route('/api/user_data')
def api_user_data():
    if 'user_id' not in session:
        return jsonify({'error': 'Not logged in'}), 401
    user = User.query.get(session['user_id'])
    return jsonify({
        'id': user.id, 'username': user.username, 'email': user.email,
        'full_name': user.full_name, 'phone': user.phone,
        'bank_balance': user.bank_balance, 'blockchain_balance': user.blockchain_balance,
        'upi_id': user.upi_id, 'wallet_address': user.wallet_address,
        'is_verified': user.is_verified, 'bank_added': user.bank_added
    })

# ========== RUN THE APP ==========
if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True)