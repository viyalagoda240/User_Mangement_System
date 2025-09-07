from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, TextAreaField, SubmitField, TelField, BooleanField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional

class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(), Email()], render_kw={"placeholder": "Enter your email"})
    password = PasswordField('Password', validators=[DataRequired()], render_kw={"placeholder": "Enter your password"})
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    fullName = StringField('Full Name', validators=[DataRequired(), Length(max=100)], 
                          render_kw={"placeholder": "Enter your full name"})
    nameWithInitials = StringField('Name with Initials', validators=[DataRequired(), Length(max=100)], 
                                  render_kw={"placeholder": "e.g., A.B. Perera"})
    registrationNo = StringField('Registration/Employee No', validators=[DataRequired(), Length(max=45)], 
                                render_kw={"placeholder": "Enter registration number"})
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=100)], 
                       render_kw={"placeholder": "Enter your email"})
    confirmEmail = StringField('Confirm Email', validators=[DataRequired(), Email(), EqualTo('email')], 
                              render_kw={"placeholder": "Confirm your email"})
    telNo = TelField('Telephone Number', validators=[DataRequired(), Length(min=10, max=10)], 
                    render_kw={"placeholder": "07XXXXXXXX"})
    whatsappNo = TelField('WhatsApp Number (optional)', validators=[Optional(), Length(min=10, max=10)], 
                         render_kw={"placeholder": "07XXXXXXXX (optional)"})
    purposeOfAccess = TextAreaField('Purpose of Access (optional)', validators=[Optional()], 
                                   render_kw={"placeholder": "Briefly describe why you need access", "rows": 3})
    
    # Dropdown fields - choices will be added in the route
    title_id = SelectField('Title', coerce=int, validators=[Optional()], 
                          render_kw={"class": "form-select"})
    department_id = SelectField('Department/Faculty', coerce=int, validators=[Optional()], 
                               render_kw={"class": "form-select"})
    role_id = SelectField('User Type', coerce=int, validators=[DataRequired()], 
                         render_kw={"class": "form-select"})
    
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)], 
                            render_kw={"placeholder": "Minimum 6 characters"})
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')], 
                                    render_kw={"placeholder": "Re-enter your password"})
    agreeTerms = BooleanField('I agree to the terms and conditions', validators=[DataRequired()])
    submit = SubmitField('Submit Application')

class AddUserForm(FlaskForm):
    fullName = StringField('Full Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    role_id = SelectField('Role', coerce=int, validators=[DataRequired()])
    # Add other fields as needed
    submit = SubmitField('Add User')