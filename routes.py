from app import app, db
from flask import render_template, redirect, url_for, flash, request, session, jsonify
from models import User, Role, Title, Department
from forms import LoginForm, RegistrationForm, AddUserForm  
from werkzeug.security import generate_password_hash, check_password_hash

@app.route('/')
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        # 1. Find user by email
        user = User.query.filter_by(email=form.email.data).first()
        # 2. Check if user exists and password is correct
        if user and check_password_hash(user.password, form.password.data):
            # 3. Log the user in by storing their ID in the session
            session['user_id'] = user.user_id
            session['user_email'] = user.email
            session['user_role'] = user.role.role
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Check your email and password.', 'danger')
    return render_template('index.html', form=form)

@app.route('/dashboard')
def dashboard():
    # Check if user is logged in
    if 'user_id' not in session:
        flash('Please log in first.', 'warning')
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    # Add choices for dropdowns from the database
    form.title_id.choices = [(t.title_id, t.title) for t in Title.query.all()]
    form.department_id.choices = [(d.department_id, d.department) for d in Department.query.all()]
    form.role_id.choices = [(r.role_id, r.role) for r in Role.query.all()]

    if form.validate_on_submit():
        # Check if email already exists
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'danger')
            return render_template('registration.html', form=form)
        
        # Create a new user with status 'Pending'
        new_user = User(
            fullName=form.fullName.data,
            nameWithInitials=form.nameWithInitials.data,
            registrationNo=form.registrationNo.data,
            email=form.email.data,
            telNo=form.telNo.data,
            whatsappNo=form.whatsappNo.data,
            purposeOfAccess=form.purposeOfAccess.data,
            title_id=form.title_id.data,
            department_id=form.department_id.data,
            role_id=form.role_id.data,
            password=generate_password_hash(form.password.data),
            userStatus=0,
            accessStatus='Pending'
        )
        db.session.add(new_user)
        db.session.commit()
        flash('Your application has been submitted for approval!', 'success')
        return redirect(url_for('login'))
    return render_template('registration.html', form=form)

@app.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    user = User.query.get(session['user_id'])
    return render_template('profile.html', user=user)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

# @app.route('/admin/users')
# def admin_users():
#     # Check if user is admin
#     if 'user_id' not in session or session.get('user_role') != 'Administrator':
#         flash('Access denied. Administrator privileges required.', 'danger')
#         return redirect(url_for('dashboard'))
    
#     users = User.query.all()
#     roles = Role.query.all()
#     access_requests = User.query.filter_by(accessStatus='Pending').all()
    
#     return render_template('user_management.html', 
#                          users=users, 
#                          roles=roles, 
#                          access_requests=access_requests)

@app.route('/admin/user/<int:user_id>')
def get_user(user_id):
    if 'user_id' not in session or session.get('user_role') != 'Administrator':
        return jsonify({'error': 'Access denied'}), 403
    
    user = User.query.get_or_404(user_id)
    return jsonify({
        'user_id': user.user_id,
        'first_name': user.fullName.split()[0] if user.fullName else '',
        'last_name': ' '.join(user.fullName.split()[1:]) if user.fullName else '',
        'email': user.email,
        'role_id': user.role_id,
        'userStatus': user.userStatus,
        'restrictions': user.restrictions or ''
    })

@app.route('/admin/update_status', methods=['POST'])
def update_user_status():
    if 'user_id' not in session or session.get('user_role') != 'Administrator':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    data = request.get_json()
    user = User.query.get(data['user_id'])
    if user:
        user.userStatus = data['status']
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'User not found'})

@app.route('/admin/update_request_status', methods=['POST'])
def update_request_status():
    if 'user_id' not in session or session.get('user_role') != 'Administrator':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    data = request.get_json()
    user = User.query.get(data['user_id'])
    if user:
        user.accessStatus = data['status']
        if data['status'] == 'Approved':
            user.userStatus = 1  # Activate user
        db.session.commit()
        return jsonify({'success': True})
    return jsonify({'success': False, 'message': 'User not found'})

@app.route('/update_profile', methods=['POST'])
def update_profile():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    data = request.get_json()
    user = User.query.get(session['user_id'])
    
    if user:
        section = data.get('section')
        if section == 'personalInfo':
            user.fullName = data['data'].get('fullName', user.fullName)
            user.nameWithInitials = data['data'].get('nameWithInitials', user.nameWithInitials)
            user.registrationNo = data['data'].get('registrationNo', user.registrationNo)
        elif section == 'contactInfo':
            user.email = data['data'].get('email', user.email)
            user.telNo = data['data'].get('telNo', user.telNo)
            user.whatsappNo = data['data'].get('whatsappNo', user.whatsappNo)
        
        db.session.commit()
        return jsonify({'success': True})
    
    return jsonify({'success': False, 'message': 'User not found'})

@app.route('/change_password', methods=['POST'])
def change_password():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    data = request.get_json()
    user = User.query.get(session['user_id'])
    
    if user and check_password_hash(user.password, data['current_password']):
        if data['new_password'] == data['confirm_password']:
            user.password = generate_password_hash(data['new_password'])
            db.session.commit()
            return jsonify({'success': True})
        else:
            return jsonify({'success': False, 'message': 'New passwords do not match'})
    else:
        return jsonify({'success': False, 'message': 'Current password is incorrect'})

@app.route('/upload_profile_picture', methods=['POST'])
def upload_profile_picture():
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    # This is a simplified version - you'd need to handle file uploads properly
    if 'profile_picture' in request.files:
        # Handle file upload logic here
        # Save the file and update user's profile_picture field
        return jsonify({'success': True})
    
    return jsonify({'success': False, 'message': 'No file uploaded'})

@app.route('/admin/add_user', methods=['GET', 'POST'])
def add_user():
    if 'user_id' not in session or session.get('user_role') != 'Administrator':
        flash('Access denied. Administrator privileges required.', 'danger')
        return redirect(url_for('dashboard'))
    
    if request.method == 'POST':
        # Handle user creation logic here
        # You'll need to create a form similar to registration
        flash('User added successfully!', 'success')
        return redirect(url_for('admin_users'))
    
    # For GET request, you might want to render a form
    return redirect(url_for('admin_users'))  # Or render an add user for

@app.route('/admin/users', methods=['GET', 'POST'])
def admin_users():
    if 'user_id' not in session or session.get('user_role') != 'Administrator':
        flash('Access denied. Administrator privileges required.', 'danger')
        return redirect(url_for('dashboard'))
    
    form = AddUserForm()
    # Populate choices
    form.role_id.choices = [(r.role_id, r.role) for r in Role.query.all()]
    
    if form.validate_on_submit():
        # Handle form submission to add user
        # Your user creation logic here
        flash('User added successfully!', 'success')
        return redirect(url_for('admin_users'))
    
    users = User.query.all()
    roles = Role.query.all()
    access_requests = User.query.filter_by(accessStatus='Pending').all()
    
    return render_template('user_management.html', 
                         users=users, 
                         roles=roles, 
                         access_requests=access_requests,
                         form=form)  # Pass the form to template

@app.route('/admin/edit_user', methods=['POST'])  # Remove <int:user_id> from URL
def edit_user():
    if 'user_id' not in session or session.get('user_role') != 'Administrator':
        return jsonify({'success': False, 'message': 'Access denied'}), 403
    
    # Get user_id from form data instead of URL
    user_id = request.form.get('user_id')
    user = User.query.get(user_id)
    
    if user:
        # Update user fields
        user.fullName = request.form.get('fullName', user.fullName)
        user.email = request.form.get('email', user.email)
        user.role_id = request.form.get('role_id', user.role_id)
        
        db.session.commit()
        return jsonify({'success': True, 'message': 'User updated successfully'})
    
    return jsonify({'success': False, 'message': 'User not found'})