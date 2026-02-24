from flask import Flask, render_template, request, redirect, session, url_for, flash
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = 'your_secret_key'

def get_db_connection():
    connection = None
    try:
        connection = mysql.connector.connect(
            host='localhost',
            database='typroject',
            user='mydatabase',
            password='your_password'
        )
    except Error as e:
        print(f"Error: {e}")
    return connection

def log_user_interaction(user_id, interaction_type, interaction_details):
    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor()
            query = "INSERT INTO user_interactions (user_id, interaction_type, interaction_details) VALUES (%s, %s, %s)"
            cursor.execute(query, (user_id, interaction_type, interaction_details))
            connection.commit()
            cursor.close()
        except Error as e:
            print(f"Error while logging interaction: {e}")
        finally:
            connection.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register'))

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            query = "INSERT INTO users (name, email, password) VALUES (%s, %s, %s)"
            cursor.execute(query, (name, email, password))
            connection.commit()
            cursor.close()
            connection.close()
            flash('Registration successful!', 'success')
            return redirect(url_for('after_Login'))  
        else:
            flash('Failed to connect to the database.', 'danger')
    return render_template('registration.html')

@app.route('/register-company', methods=['GET', 'POST'])
def register_company():
    if request.method == 'POST':
        C_Name = request.form['C_Name']  
        company_id = request.form['company_id']  
        c_loc = request.form['c_loc']
        DIN = request.form['DIN']
        c_pancard = request.form['c_pancard']
        TR = request.form['TR']
        NOC_No = request.form['NOC_No']
        GSTIN = request.form['GSTIN']
        AOA_MOA_no = request.form['AOA_MOA_no']
        website = request.form['website']
        services_offered = request.form['services_offered']  
        contact_info = request.form['contact_info'] 
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            flash('Passwords do not match!', 'danger')
            return redirect(url_for('register_company'))

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            query = "INSERT INTO companies (company_id, C_Name, c_loc, DIN, c_pancard, TR, NOC_No, GSTIN, AOA_MOA_no, website, services_offered, contact_info, password) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
            cursor.execute(query, (company_id, C_Name, c_loc, DIN, c_pancard, TR, NOC_No, GSTIN, AOA_MOA_no, website, services_offered, contact_info, password))
            connection.commit()
            cursor.close()
            connection.close()
            flash('Company registration successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Failed to connect to the database.', 'danger')
    return render_template('registration.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/gallery')
def gallery():
    return render_template('gallery.html')


@app.route('/feedback', methods=['GET', 'POST'])
def feedback():
    if request.method == 'POST':
        return submit_feedback()
    return render_template('feedback.html')

@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    name = request.form['name']
    email = request.form['email']
    rating = request.form['rating']
    comments = request.form['comments']

    if not name or not email or not rating or not comments:
        flash('All fields are required!', 'danger')
        return redirect(url_for('feedback'))

    connection = get_db_connection()
    if connection:
        try:
            cursor = connection.cursor()
            query = "INSERT INTO feedback (name, email, rating, comments) VALUES (%s, %s, %s, %s)"
            cursor.execute(query, (name, email, rating, comments))
            connection.commit()
            cursor.close()
            connection.close()
            flash('Thank you for your feedback!', 'success')
            
            
            user_id = session.get('user_id')  
            log_user_interaction(user_id, "Feedback Submission", f"Rating: {rating}, Comments: {comments}")
            
        except Error as e:
            print(f"Error while inserting feedback: {e}")
            flash('An error occurred while submitting your feedback.', 'danger')
    else:
        flash('Failed to connect to the database.', 'danger')

    return redirect(url_for('index'))

@app.route('/report')
def report():
    return render_template('report.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            query = "SELECT id, email, name FROM users WHERE email = %s AND password = %s"
            cursor.execute(query, (email, password))
            user = cursor.fetchone()
            cursor.close()
            connection.close()

            if user:
                session['user_id'] = user[0]
                session['user_email'] = user[1]  
                session['user_name'] = user[2]  
                flash('Login successful!', 'success')
                return redirect(url_for('after_Login'))  
            else:
                flash('Login failed. Please check your email and password.', 'danger')
        else:
            flash('Failed to connect to the database.', 'danger')
    return render_template('login.html')

@app.route('/after_Login')
def after_Login():
    if 'user_email' in session: 
        return render_template('after_Login.html')  
    else:
        flash('Please log in first.', 'warning')
        return redirect(url_for('login'))

@app.route('/companies')
def show_companies():
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT C_Name, c_loc, services_offered, contact_info, website FROM companies")
        companies = cursor.fetchall()
        cursor.close()
        connection.close()

        user_id = session.get('user_id')
        log_user_interaction(user_id, "View Companies", "User viewed registered companies")
        
        return render_template('companies.html', companies=companies)
    else:
        flash('Failed to connect to the database.', 'danger')
        return redirect(url_for('index'))

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('login'))

@app.route('/show_ngos')
def show_ngos():
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
        cursor.execute("SELECT sr_no, name FROM ngos")
        ngos = cursor.fetchall()
        cursor.close()
        connection.close()

        user_id = session.get('user_id')
        log_user_interaction(user_id, "View NGOs", "User viewed NGOs")
        
        return render_template('ngos.html', ngos=ngos)
    else:
        flash('Failed to connect to the database.', 'danger')
        return redirect(url_for('index'))

@app.route('/ngo_details/<int:sr_no>')
def ngo_details(sr_no):
    connection = get_db_connection()
    
    if connection:
        cursor = connection.cursor()
        try:
            cursor.execute("SELECT * FROM ngos WHERE sr_no = %s", (sr_no,))
            ngo = cursor.fetchone()
            cursor.close()
            connection.close()
            
            if ngo:
                return render_template('ngo_details.html', ngo=ngo)
            else:
                flash('NGO not found.', 'danger')
                return redirect(url_for('show_ngos'))
        except Error as e:
            print(f"Database error: {e}")
            flash('An error occurred while fetching NGO details.', 'danger')
            return redirect(url_for('show_ngos'))
    else:
        flash('Failed to connect to the database.', 'danger')
        return redirect(url_for('index'))


@app.route('/government_schemes')
def government_schemes():
    connection = get_db_connection()
    if connection:
        cursor = connection.cursor()
       
        cursor.execute("SELECT scheme_name, description, eligibility_criteria, benefits, contact_info, website FROM government_schemes")
        schemes = cursor.fetchall()
        cursor.close()
        connection.close()

       
        user_id = session.get('user_id')
        log_user_interaction(user_id, "View Government Schemes", "User viewed government schemes")
        
        return render_template('government_schemes.html', schemes=schemes)
    else:
        flash('Failed to connect to the database.', 'danger')
        return redirect(url_for('index'))


@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        connection = get_db_connection()
        if connection:
            cursor = connection.cursor()
            query = "SELECT name FROM admin WHERE email = %s AND password = %s"
            cursor.execute(query, (email, password))
            admin = cursor.fetchone()
            cursor.close()
            connection.close()

            if admin:
                session['admin_logged_in'] = True
                session['admin_name'] = admin[0]  
                flash('Login successful!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Invalid login credentials', 'danger')
        else:
            flash('Failed to connect to the database.', 'danger')
    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    user_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM ngos")
    ngo_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM feedback")
    feedback_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM companies")
    company_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM government_schemes")
    scheme_count = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return render_template('admin_dashboard.html', user_count=user_count, ngo_count=ngo_count,
                           feedback_count=feedback_count, company_count=company_count, scheme_count=scheme_count)


@app.route('/admin_logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_name', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('admin_login'))

@app.route('/logoutadmin')
def logoutadmin():
    session.pop('admin_email', None) 
    return redirect(url_for('admin_login'))  

@app.route('/users_list')
def users_list():
    connection = get_db_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT name, email FROM users")
    users = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('users_list.html', users=users)

@app.route('/ngos_list')
def ngos_list():
    connection = get_db_connection()
    cursor = connection.cursor()

   
    cursor.execute("SELECT name, location, contact_info FROM ngos") 
    ngos = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('ngos_list.html', ngos=ngos)

@app.route('/feedback_list')
def feedback_list():
    connection = get_db_connection()
    cursor = connection.cursor()

    
    cursor.execute("SELECT name, email, rating, comments FROM feedback")  
    feedback = cursor.fetchall()
    
    print(feedback) 

    cursor.close()
    connection.close()

    if not feedback:  
        print("No feedback found!")

    return render_template('feedback_list.html', feedback=feedback)


@app.route('/companies_list')
def companies_list():
    connection = get_db_connection()
    cursor = connection.cursor()

    
    cursor.execute("SELECT c_name, contact_info, services_offered,website FROM companies")  
    companies = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('companies_list.html', companies=companies)

@app.route('/government_schemes_list')
def government_schemes_list(): 
    connection = get_db_connection()
    cursor = connection.cursor()

   
    cursor.execute("SELECT scheme_name, description, contact_info, website FROM government_schemes")  
    government_schemes = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('government_schemes_list.html', government_schemes=government_schemes) 



if __name__ == '__main__':
    app.run(debug=True)
