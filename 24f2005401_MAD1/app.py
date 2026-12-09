import sqlite3
from flask import Flask,render_template,request, redirect, url_for,session, flash
from datetime import datetime, date


app = Flask (__name__)

app.secret_key = 'placement_portal_2026'


def init_db():
    con=sqlite3.connect('placement.db')
    cur=con.cursor()
    user_qry='''create table if not exists user(userid INTEGER Primary Key autoincrement, name text not null, email text not null unique, username text not null unique, password text not null, 
            role text not null check( role in('Student', 'Company', 'Admin')) )'''
    
    company_approval_query='''create table if not exists approve (name text not null, email text not null unique primary key, username text not null unique, password text not null,hrcontact integer not null, 
            website text not null, address text not null, country text not null, state text not null, pincode integer not null 
            
            )'''
    
    student_query=''' create table if not exists student(studentid integer primary key autoincrement, name text not null, email not null, dob date, mobileno integer, department text)
                    '''
    
    company_query='''create table if not exists company (companyid integer primary key autoincrement, name text not null, email text not null unique,hrcontact integer not null, 
            website text not null,address text not null, country text not null, state text not null, pincode integer not null 
            
            )'''
    
    placementdrive_query='''create table if not exists placement_drive  (driveid integer primary key autoincrement, drivename text, jobtitle text, jobdesc text, eligibility text, 
                            deadline date, status not null check(status in('Live', 'Closed')), start date, company_id integer, Mode Text check(Mode IN ('Online', 'Offline'))
                        
                        )'''
    
    placementapplications_query='''create table if not exists placement_applications (applicationid integer primary key autoincrement, studentid integer, driveid  integer, applicationdate date,
                            status not null check( status in('Applied', 'Shortlisted', 'Selected','Rejected')), Remarks text)
            
            '''
    company_info='''create table if not exists companyinfo(companyid integer primary key, info text)
    '''

    cur.execute(user_qry)
    cur.execute(company_approval_query)
    cur.execute(company_query)
    cur.execute(student_query)
    cur.execute(placementdrive_query)
    cur.execute(placementapplications_query)
    cur.execute(company_info)
    con.commit()
    cur.execute('insert or ignore into user (name, email, username, password, role) values("admin","admin","admin","admin","Admin")')
    con.commit()
    con.close()



@app. route("/")
def m():
    return render_template("Login.html")


@app. route("/index")
def index():
    return render_template("Login.html")





@app.route('/studregistration')
def student_register():
    return render_template('Registration.html')

@app.route('/compregistration')
def company_register():
    return render_template('CReg.html')


@app.route('/stdregister', methods=['POST'])
def sregister():
    
    try:
        name=request.form.get('fname')
        mail=request.form.get('email')
        usname=request.form.get('username')
        pswd=request.form.get('password')

        con=sqlite3.connect('placement.db')
        cur=con.cursor()
        cur.execute(
            '''
            insert into user(name, email, username, password, role) values(?, ?, ?, ?, "Student")
            ''', (name, mail, usname,pswd)
        )

        cur.execute(
            '''
            insert into student(name, email) values(?, ?)
            ''', (name, mail)
        )
        con.commit()
        con.close()

        return redirect(url_for('index'))
        
    except Exception as e:
        return f"Error:{e}"

@app.route('/companyregistration', methods=['POST'])
def cregister():
    
    try:
        name=request.form.get('cname')
        mail=request.form.get('email')
        usname=request.form.get('username')
        pswd=request.form.get('password')
        hrc=request.form.get('hrcontact')
        web=request.form.get('website')
        adr=request.form.get('address')
        country=request.form.get('country')
        state=request.form.get('state')
        pin=request.form.get('pincode')

        con=sqlite3.connect('placement.db')
        cur=con.cursor()
        cur.execute(
            '''
             insert into approve values(?, ?, ?, ?, ?,?,?, ?, ?, ?)
            ''', (name, mail, usname,pswd, hrc, adr,web,country, state, pin)
        )
        con.commit()
        con.close()

        return redirect(url_for('index'))
        
    except sqlite3.IntegrityError as e:
        if "username" in str(e):
            flash("Username already exists. Please choose another.", "danger")
        elif "email" in str(e):
            flash("Email is already registered.", "danger")
        else:
            flash("Database error: Unique constraint failed.", "danger")
        return redirect(url_for('company_register'))
    except Exception as e:
        return f"Error: {e}"
    finally:
        con.close()





@app. route("/login", methods=['POST','GET'])
def login():
    
    mail=request.form.get('email')
    pswd=request.form.get('password')

    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()
    
    
    
    cur.execute("Select * from user where email=? and password=?",(mail,pswd))
    user=cur.fetchone()
    con.close()

    if user:
        session['userid']=user['userid']
        session['role']=user['role']
        session['name']=user['name']
        session['email']=user['email']

        if user['role']=="Admin":
            return redirect(url_for('admin_dashboard'))
        elif user['role']=="Student":
            return redirect(url_for('student_dashboard'))
        elif user['role']=="Company":
            return redirect(url_for('company_dashboard'))

    else:
        return render_template('login.html', error="Invalid Username or Password. Please try again.")
    return render_template('login.html')




@app.route('/company_dashboard')
def company_dashboard():
    if 'role' not in session or session['role'] != 'Company':
        return redirect(url_for('index'))
    
    log_id=session['email']
    log_name=session['name']
    
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()
    
    cur.execute("select * from company where email=?",(log_id,))
    data=cur.fetchone()
    session['companyid']=data['companyid']
    cid=session['companyid']

    cur.execute('''insert or ignore into companyinfo(companyid) values(?) 
                ''',(cid, ))

    cur.execute('''
        UPDATE placement_drive 
        SET status = 'Closed' 
        WHERE deadline < DATE('now') AND status = 'Live'
    ''')
    con.commit()

    cur.execute('select * from placement_drive where company_id=? and status="Live" ', (cid, ))
    livedrive=cur.fetchall()

    cur.execute('select * from placement_drive where company_id=? and status="Closed" ', (cid, ))
    closedrive=cur.fetchall()


    return render_template('CompanyDash.html', company_name=log_name, livedrive=livedrive,closedrive=closedrive)




@app.route('/editinfo')
def edit_info():

    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    cid=session['companyid']
    cname=session['name'] 

    cur.execute("select * from companyinfo where companyid=?",(cid, ))
    cinfo=cur.fetchone()

    return render_template('editinfo.html', cinfo=cinfo, cname=cname)


                   

@app.route('/edit_company_info/<cid>', methods=['POST'])
def edit_company_info(cid):

    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    info=request.form.get('info')

    cur.execute("update companyinfo set info=? where companyid=?",(info, cid))
    con.commit()

    flash("Company profile successfully updated!", "success")

    return redirect(url_for('company_dashboard'))






@app.route('/createdrivepage')
def createdrivepage():
    return render_template('createdrive.html')



@app.route('/createdrive', methods=['POST'])
def createdrive():

    dname=request.form.get('Dname')
    title=request.form.get('title')
    jobdesc=request.form.get('jobdesc')
    eligibility=request.form.get('eligibility')
    deadline=request.form.get('deadline')
    today=date.today().isoformat()
    mode=request.form.get('mode')
    cid=session['companyid']



    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()
    cur.execute('''
                insert into placement_drive(drivename, jobtitle, jobdesc, eligibility, deadline, status, start,company_id,mode) values(?,?,?,?,?,?,?,?,?)
                ''',(dname,title,jobdesc,eligibility,deadline,"Live",today,cid,mode)
                )
    con.commit()
    con.close()

    return redirect(url_for('company_dashboard'))


@app.route('/complete_drive/<driveid>')
def complete_drive(driveid):

    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    cur.execute('Update placement_drive set status="Closed" where driveid=?',(driveid, ))
    con.commit()
    con.close()

    if session['role']=='Company':
        return redirect(url_for('company_dashboard'))
    elif session['role']=='Admin':
        return redirect(url_for('admin_dashboard'))
    




@app.route('/review_application/<driveid>')
def review_application(driveid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    session['driveid']=driveid

    cur.execute("select drivename, jobtitle from placement_drive where driveid=?",(driveid, ))
    driveinfo=cur.fetchone()

    cur.execute('''select s.name, s.department,  pd.drivename, pd.jobtitle, pa.applicationid, pa.driveid
                    from student s, placement_drive pd, placement_applications pa where
                    s.studentid=pa.studentid and pa.driveid=pd.driveid and pd.driveid=? and pa.status="Applied"              
                ''',(driveid, ))
    data=cur.fetchall()

    cur.execute(''' select s.name, pa.status, pa.applicationid
                from student s, placement_drive pd, placement_applications pa 
                where
                s.studentid=pa.studentid and pa.driveid=pd.driveid and pd.driveid=? and pa.status="Shortlisted"''',
                (driveid, ))
    srt=cur.fetchall()

    return render_template("review_application.html",driveid=driveid, driveinfo=driveinfo, data=data,srt=srt)



@app.route('/update_status/<applicationid>', methods=['POST'])
def update_status(applicationid):

    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    apid=applicationid

    
    status=request.form.get('status')

    cur.execute('''
                update placement_applications set status=? where applicationid=?
                ''',(status,apid))
    
    con.commit()

    return redirect(url_for('review_application',driveid=session['driveid']))



@app.route('/status_select/<applicationid>')
def status_select(applicationid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    apid=applicationid

    cur.execute('update placement_applications set status="Selected" where applicationid=?',(apid,))
    con.commit()

    return redirect(url_for('review_application',driveid=session['driveid']))



@app.route('/status_reject/<applicationid>')
def status_reject(applicationid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    apid=applicationid

    cur.execute('update placement_applications set status="Rejected" where applicationid=?',(apid,))
    con.commit()

    return redirect(url_for('review_application',driveid=session['driveid']))













@app.route('/student_dashboard')
def student_dashboard():
    if 'role' not in session or session['role'] != 'Student':
        return redirect(url_for('index'))
    
    log_id=session['email']
    # log_name=session['name']

    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    cur.execute("select * from student where email=?",(log_id, ))
    stud=cur.fetchone()
    session['studid']=stud['studentid']

    sname=stud['name']

    cur.execute("select name from company")
    cnames=cur.fetchall()

    cur.execute("select * from placement_drive where driveid in (select driveid from placement_applications where studentid=?)",(stud['studentid'],))
    applieddrives=cur.fetchall()

    return render_template('StudentDash.html', stdid=session['studid'], cname=cnames, sname=sname, applieddrives=applieddrives)






@app.route('/applicationhistory/<stdid>')
def applicationhistory(stdid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    cur.execute('''SELECT 
            c.name AS cname, pd.jobtitle, pd.Mode, pa.status AS astatus, pa.Remarks
        FROM placement_applications pa
        JOIN placement_drive pd ON pa.driveid = pd.driveid
        JOIN company c ON pd.company_id = c.companyid
        WHERE pa.studentid = ?
                ''',(stdid, ))
    
    apphist=cur.fetchall()

    cur.execute("select name, department from student where studentid=?",(stdid, ))
    stud=cur.fetchone()

    return render_template("Student_application_history.html", apphist=apphist, stud=stud,stdid=stdid)
    







@app.route('/view_profile/<stdid>')
def view_profile(stdid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()
    studid=session['studid']
    

    cur.execute("select * from student where studentid=?",(studid, ))
    data=cur.fetchone()

    fdob = datetime.strptime(data['dob'], '%Y-%m-%d').strftime('%d-%m-%Y') if data['dob'] else "Not Provided"

   

    return render_template("ProfileView.html",stdid=stdid, data=data, fdob=fdob)

@app.route('/edit_profile/<stdid>')
def edit_profile(stdid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()
    studid=session['studid']

    cur.execute("select * from student where studentid=?",(studid, ))
    data=cur.fetchone()

    
    

    return render_template("editprofile.html", stdid=stdid,  data=data)



@app.route('/editstudent/<stdid>', methods=['GET', 'POST'])
def editstudent(stdid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    std=session['studid']
    name=request.form.get('name')
    email=request.form.get('email')
    dob=request.form.get('dob')
    # print(f"DEBUG: Received DOB is {dob}")
    department=request.form.get('department')
    mobileno=request.form.get('mobno')

    cur.execute("update student set name=?, email=?, dob=?,mobileno=?,department=? where studentid=?",(name,email,dob,mobileno,department,std))
    cur.execute("update student set dob=? where studentid=?",(dob,std))

    con.commit()

    return redirect(url_for('view_profile', stdid=stdid))



    







    
@app.route('/view_company/<name>')
def view_company(name): 
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()
    studid=session['studid']

    cur.execute('''select * from placement_drive where 
                company_id in(select companyid from company where name=?)
                and status="Live"
                and driveid not in(select driveid from placement_applications where studentid=?)
                 ''',(name, studid))
    livedrive=cur.fetchall()

    cur.execute("select companyid from company where name=?",(name, ))
    compid=cur.fetchone()
    cid=compid['companyid']
    session['compid']=compid['companyid']
    
    cur.execute("select info from companyinfo where companyid=?",(cid, ))
    info=cur.fetchone()


    return render_template('ViewCompany.html', livedrive=livedrive, name=name, info=info,stdid=studid)



@app.route('/apply_drive/<int:driveid>')
def apply_drive(driveid):
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    cid=session["compid"]
    today=date.today().isoformat()
    studid=session['studid']

    cur.execute("select name from company where companyid=?",(cid, ))
    cname=cur.fetchone()

    cur.execute("insert into placement_applications(studentid, driveid, applicationdate, status) values "
    "(?,?,?,?)",(studid,driveid,today,"Applied"))
    con.commit()

    return redirect(url_for('view_company', name=cname['name']))




    
    



@app.route('/admin_dashboard')
def admin_dashboard():
    if 'role' not in session or session['role'] != 'Admin':
        return redirect(url_for('index'))
    
    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()
    companies = []
    students = []
    approvals = []
    livedrive = []
    stdappli = []
    
    

    query="select name, email, username from user where role=?"
    
    try:
        cur.execute(query,("Company",))
        companies=cur.fetchall()

        cur.execute(query,("Student",))
        students=cur.fetchall()

        cur.execute("select name, email, username from approve")
        approvals=cur.fetchall()

        cur.execute('''
        UPDATE placement_drive 
        SET status = 'Closed' 
        WHERE deadline < DATE('now') AND status = 'Live'
        ''')
        con.commit()

        cur.execute('''
                SELECT pd.*, u.name AS company_name 
                FROM placement_drive pd
                JOIN company u ON pd.company_id = u.companyid
                WHERE pd.status = "Live"
            ''')
        livedrive = cur.fetchall()

        cur.execute('''select s.name, s.department, pd.drivename, pd.jobtitle, c.name as cname, pa.applicationdate, pa.status
                    from student s, placement_drive pd, placement_applications pa, company c
                    where s.studentid=pa.studentid and pd.driveid=pa.driveid and pd.company_id=c.companyid
                    ''')
        stdappli=cur.fetchall()



    except sqlite3.Error as e:
        print ( f"Database error{e}")
    finally:
        con.close()
    
    return render_template('AdminDashboard.html', companies=companies, students=students,approvals=approvals,livedrive=livedrive, stdappli=stdappli)
                           

@app.route('/approve_company/<username>')
def approve_company(username):

    if 'role' not in session or session['role'] != 'Admin':
        return redirect(url_for('index'))

    con=sqlite3.connect('placement.db')
    con.row_factory = sqlite3.Row
    cur=con.cursor()

    try:
        cur.execute('Select * from approve where username=?',(username,))
        user=cur.fetchone()


        if user:
            cur.execute(
            '''
            insert into user(name, email, username, password, role) values(?, ?, ?, ?, ?)
            ''', (user['name'],user['email'],user['username'],user['password'],'Company')
            )

            cur.execute(
            '''
            insert into company(name, email, hrcontact, website, address, country, state, pincode) values(?, ?, ?, ?, ?, ?, ?,?)
            ''', (user['name'],user['email'],user['hrcontact'],user['website'], user['address'],user['country'],user['state'],user['pincode'])
            )

            cur.execute("Delete from approve where username=?",(username,))

            con.commit()
    except sqlite3.Error as e:
        print ( f"Database error{e}")
        con.rollback()
    
    finally:
        con.close()
    return redirect(url_for('admin_dashboard'))











if __name__== "__main__":
    init_db()
    app.debug=True
    app.run(port=8000)
