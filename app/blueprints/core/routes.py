from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app.models.core import User

bp = Blueprint('core', __name__)

@bp.route('/')
def index():
    # Landing page (rozcestník)
    return render_template('core/index.html')

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        if user is None or not user.check_password(password):
            flash('Neplatné jméno nebo heslo', 'danger')
            return redirect(url_for('core.login'))
            
        login_user(user, remember=True)
        return redirect(url_for('admin.dashboard'))
        
    return render_template('core/login.html')

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('core.index'))