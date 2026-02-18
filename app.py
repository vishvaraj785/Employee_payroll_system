import streamlit as st
from supabase import create_client
from datetime import date, datetime
import pandas as pd


class Database:
    def __init__(self):
        url = st.secrets["SUPABASE_URL"]
        key = st.secrets["SUPABASE_KEY"]

        self.client = create_client(url, key)


class Employee:
    def __init__(self, db, employee_id_password):
        self.db = db
        self.supabase = db.client  
        self.employee_id_password = employee_id_password


    def apply_application(self, emp_id, app_type, desc):

        data = {
            "employee_id": emp_id,
            "application_type": app_type,
            "description": desc,
            "applied_date": date.today().isoformat(),
            "applied_time": datetime.now().strftime("%H:%M:%S"),
            "status": "Pending"
        }

        self.supabase.table("applications").insert(data).execute()



    def mark_attendance(self, emp_id):

        today = date.today().isoformat()

        
        result = self.supabase.table("attendance") \
            .select("*") \
            .eq("employee_id", emp_id) \
            .eq("attendance_date", today) \
            .execute()

        if result.data:
            return False

        # Insert attendance
        self.supabase.table("attendance").insert({
            "employee_id": emp_id,
            "attendance_date": today,
            "attendance_time": datetime.now().strftime("%H:%M:%S"),
            "status": "Present"
        }).execute()

        return True

    def view_attendance(self, emp_id):

        result = self.supabase.table("attendance") \
            .select("attendance_date, attendance_time, status") \
            .eq("employee_id", emp_id) \
            .order("attendance_date", desc=True) \
            .execute()

        return result.data

    def Taking_employee_data(self, name, designation, age, salary, address, joining_date, password):

        response = self.supabase.table("employee_data").insert({
            "name": name,
            "designation": designation,
            "age": age,
            "salary": salary,
            "address": address,
            "joining_date": joining_date.isoformat(),
            "password": str(password)   # store as TEXT
        }).execute()

        id1 = response.data[0]["id"]

        self.employee_id_password[id1] = password

        return id1


    def Calculate_salary(self, emp_id):

        result = self.supabase.table("employee_data") \
            .select("salary") \
            .eq("id", emp_id) \
            .execute()

        if result.data:

            base_salary = result.data[0]["salary"]

            hra = 0.2 * (base_salary or 0)
            da = 0.1 * (base_salary or 0)
            gross_salary = base_salary + hra + da
            tax = 0.1 * gross_salary
            net_salary = gross_salary - tax

            return {
                'Base salary': base_salary,
                'HRA': hra,
                'DA': da,
                'Gross salary': gross_salary,
                'Tax Deducted': tax,
                'Net salary': net_salary
            }

        return None


    def Change_Pass_Emp(self, id1, old_pass, new_pass):
            
        if id1 in self.employee_id_password and self.employee_id_password[id1] == old_pass:

            self.supabase.table("employee_data") \
                .update({"password": str(new_pass)}) \
                .eq("id", id1) \
                .execute()

            self.employee_id_password[id1] = new_pass
            return True

        return False


    def View_Details(self, id1):

        result = self.supabase.table("employee_data") \
            .select("*") \
            .eq("id", id1) \
            .execute()

        if result.data:
            return result.data[0]

        return None


    def view_applications_status(self, emp_id):

        result = self.supabase.table("applications") \
            .select("application_id, application_type, status, remarks") \
            .eq("employee_id", emp_id) \
            .execute()

        return result.data



class Admin:
    def __init__(self, db, admin_id_password, employee_id_password):
        self.db = db
        self.supabase = db.client
        self.admin_id_password = admin_id_password
        self.employee_id_password = employee_id_password
        self.emp = Employee(db, employee_id_password)


    def registerAdmin(self, admin_login_id, admin_login_pass, new_admin_id, new_admin_pass):

        if admin_login_id in self.admin_id_password and self.admin_id_password[admin_login_id] == admin_login_pass:

            self.supabase.table("about_admin").insert({
                "admin_id": new_admin_id,
                "password": str(new_admin_pass)
            }).execute()

            self.admin_id_password[new_admin_id] = new_admin_pass
            return True

        return False


    def view_all_applications(self):

        result = self.supabase.table("applications") \
            .select("application_id, employee_id, application_type, description, status, remarks") \
            .execute()

        return result.data


    def update_application_status(self, app_id, decision, remarks):

        status = "Approved" if decision == 'A' else "Rejected"

        self.supabase.table("applications") \
            .update({
                "status": status,
                "remarks": remarks
            }) \
            .eq("application_id", app_id) \
            .execute()

        return True


    def add_employee(self, name, designation, age, salary, address, joining_date, password):
        return self.emp.Taking_employee_data(
            name, designation, age, salary, address, joining_date, password
        )


    def delete_employee(self, del_id):

        self.supabase.table("attendance") \
            .delete() \
            .eq("employee_id", del_id) \
            .execute()

        self.supabase.table("employee_data") \
            .delete() \
            .eq("id", del_id) \
            .execute()
        
        self.supabase.table("applications") \
            .delete() \
            .eq("employee_id", del_id) \
            .execute()



    def update_employee(self, upd_id, name, designation, age, salary, address, joining_date):

        self.supabase.table("employee_data") \
            .update({
                "name": name,
                "designation": designation,
                "age": age,
                "salary": salary,
                "address": address,
                "joining_date": joining_date.isoformat()
            }) \
        .eq("id", int(upd_id)) \
        .execute()
        
        return True

    def view_employees(self):

        result = self.supabase.table("employee_data") \
            .select("*") \
            .execute()

        return result.data



    def view_salary_report(self):

        result = self.supabase.table("employee_data") \
            .select("id, designation, name, salary") \
            .execute()

        return result.data




st.set_page_config(page_title="Employee Payroll System", layout="centered")

st.markdown("""
<style>
.header {
  background: linear-gradient(90deg,#4b6cb7,#182848);
  padding: 18px;
  border-radius: 12px;
  color: white;
  text-align: center;
}
.card {
  background: linear-gradient(180deg, #ffffffaa, #ffffff55);
  padding: 12px;
  border-radius: 10px;
  box-shadow: 0 4px 10px rgba(0,0,0,0.08);
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="header"><h1>Employee Payroll System</h1></div>', unsafe_allow_html=True)
st.write("\n")

@st.cache_resource
def get_db():
    return Database()


if 'db' not in st.session_state:
    st.session_state.db = get_db()

    supabase = st.session_state.db.client

    # Fetch Admin credentials
    admin_res = supabase.table("about_admin") \
        .select("admin_id, password") \
        .execute()

    st.session_state.admin_id_password = {
        row["admin_id"]: row["password"] for row in admin_res.data
    }

    # Fetch Employee credentials
    emp_res = supabase.table("employee_data") \
        .select("id, password") \
        .execute()

    st.session_state.employee_id_password = {
        row["id"]: row["password"] for row in emp_res.data
    }


def refresh_credentials():

    supabase = st.session_state.db.client

    admin_res = supabase.table("about_admin") \
        .select("admin_id, password") \
        .execute()

    st.session_state.admin_id_password = {
        row["admin_id"]: row["password"] for row in admin_res.data
    }

    emp_res = supabase.table("employee_data") \
        .select("id, password") \
        .execute()

    st.session_state.employee_id_password = {
        row["id"]: row["password"] for row in emp_res.data
    }


emp_logic = Employee(st.session_state.db, st.session_state.employee_id_password)
admin_logic = Admin(st.session_state.db, st.session_state.admin_id_password, st.session_state.employee_id_password)


col1, col2, col3, col4 = st.columns(4)
with col1:
    if st.button("1. Register", key="register"):
        st.session_state.page = 'register'
with col2:
    if st.button("2. Admin Login", key="admin_login"):
        st.session_state.page = 'admin_login'
with col3:
    if st.button("3. Employee Login", key="emp_login"):
        st.session_state.page = 'emp_login'
with col4:
    if st.button("0. Exit", key="exit"):
        st.session_state.page = 'exit'

if 'page' not in st.session_state:
    st.session_state.page = None

st.write("---")


def page_register():
    st.subheader("Register")
    reg_type = st.radio("Register as:", ("Admin (requires existing admin)", "Employee"))

    if reg_type.startswith("Admin"):
        st.info("To register a new admin you must provide an existing admin's credentials first.")

        with st.form("register_admin_form"):
            login_admin_id = st.text_input("Existing Admin id")
            login_admin_pass = st.text_input("Existing Admin password", type='password')
            new_admin_id = st.text_input("New Admin id")
            new_admin_pass = st.text_input("New Admin password", type='password')
            submitted = st.form_submit_button("Register Admin")

        if submitted:
            ok = admin_logic.registerAdmin(login_admin_id, login_admin_pass, new_admin_id, new_admin_pass)

            if ok:
                st.success("New admin created successfully")
                refresh_credentials()
            else:
                st.error("Failed to create admin. Check existing admin credentials.")

    else:
        st.info("Register a new Employee")

        with st.form("register_emp_form"):
            name = st.text_input("name")
            designation=st.text_input("designation")
            age=st.text_input("age")
            salary=st.number_input("Salary, please enter correct value")
            address=st.text_input("address")
            joining_date=st.date_input("joining_date")
            password = st.text_input("password")

            submitted = st.form_submit_button("Register Employee")

        if submitted:
            try:
                supabase = st.session_state.db.client

                response = supabase.table("employee_data").insert({
                    "name": name,
                    "designation":designation,
                    "age":int(age),
                    "salary":int(salary),
                    "address":address,
                    "joining_date":joining_date.isoformat(),
                    "password": str(password)

                }).execute()

                new_id = response.data[0]["id"]

                st.session_state.employee_id_password[new_id] = password

                st.success(f"Employee Registered. id: {new_id}")

                refresh_credentials()

            except Exception as e:
                st.error(f"Error: {e}")



def page_admin_login():
    st.subheader("Admin Login")
    with st.form("admin_login_form"):
        admin_id = st.text_input("Admin id")
        admin_pass = st.text_input("password", type='password')
        submitted = st.form_submit_button("Login")

    if submitted:
        if admin_id in st.session_state.admin_id_password and \
           st.session_state.admin_id_password[admin_id] == admin_pass:

            st.session_state.admin_logged_in = admin_id
            st.session_state.page = 'admin_panel'
        else:
            st.error("Admin id Not Found or Wrong password")


def page_admin_panel():
    st.subheader(f"Admin Panel — {st.session_state.get('admin_logged_in')}")

    menu = st.selectbox("Choose operation:", [
        "Select",
        "Add Employee",
        "Delete Employee",
        "Update Employee",
        "View Employees",
        "Calculate salary",
        "View salary Report",
        "View applications",
        "Update Application status",
        "Logout"
    ])

    if menu == "Select":
        pass

    elif menu == "Add Employee":
        with st.form("add_emp_form"):
            name = st.text_input("name")
            designation = st.text_input("designation")
            age = st.number_input("age", min_value=18, max_value=80, step=1)
            salary = st.number_input("salary", min_value=0, step=100)
            address = st.text_input("address")
            joining_date = st.date_input("joining_date")
            password = st.text_input("password")
            submitted = st.form_submit_button("Add Employee")

        if submitted:
            try:
                emp_id = admin_logic.add_employee(
                    name, designation, int(age), int(salary),
                    address, joining_date, password
                )
                st.success(f"Employee added with id: {emp_id}")
                refresh_credentials()

            except Exception as e:
                st.error(f"Error: {e}")

    elif menu == "Delete Employee":
        del_id = st.text_input("Enter Employee id to delete")

        if st.button("Delete"):
            try:
                admin_logic.delete_employee(int(del_id))
                st.success("Employee Deleted")
                refresh_credentials()

            except Exception as e:
                st.error(f"Error: {e}")

    elif menu == "Update Employee":
        
        upd_id = st.text_input("Enter Employee id to update")

        if st.button("Load Employee") and upd_id:
            supabase = st.session_state.db.client

            result = supabase.table("employee_data") \
                .select("*") \
                .eq("id", int(upd_id)) \
                .execute()

            if result.data:
                st.session_state.employee = result.data[0]   
            else:
                st.error("Employee not found")
            try:
                supabase = st.session_state.db.client

                if result.data:
                    row = result.data[0]

                    with st.form(key="update_emp_form"):
                        name = st.text_input("name", value=row["name"])
                        designation = st.text_input("designation", value=row["designation"])
                        age = st.number_input("age", value=int(row["age"]))
                        salary = st.number_input("salary", value=int(row["salary"]))
                        address = st.text_input("address", value=row["address"])
                        joining_date = st.date_input(
                        "joining_date",
                        value=pd.to_datetime(row["joining_date"]).date()
                        )

                        submitted = st.form_submit_button("Update Employee")

                    if submitted:
                        res=admin_logic.update_employee(
                            int(upd_id), name, designation,
                            int(age), int(salary),
                            address, joining_date
                        )
                        if res.data:
                            st.success("Employee Updated Successfully!")
                        else:
                            st.error("Update failed!")
                    

                else:
                    st.error("Employee not found")

            except Exception as e:
                st.error(f"Error: {e}")

    elif menu == "View Employees":
        rows = admin_logic.view_employees()

        if not rows:
            st.info("No employees yet")
        else:
            df = pd.DataFrame(rows)
            st.dataframe(df)

    elif menu == "Calculate salary":
        emp_id = st.text_input("Enter Employee id to calculate salary")

        if st.button("Calculate"):
            try:
                res = emp_logic.Calculate_salary(int(emp_id))

                if res:
                    for k, v in res.items():
                        st.write(f"**{k}:** {v}")
                else:
                    st.error("Employee id not found")

            except Exception as e:
                st.error(f"Error: {e}")

    elif menu == "View salary Report":
        rows = admin_logic.view_salary_report()

        if rows:
            df = pd.DataFrame(rows)
            st.dataframe(df)
        else:
            st.info("No data")
        

    elif menu == "View applications":
        apps = admin_logic.view_all_applications()

        if not apps:
            st.info("No applications found")
        else:
            df = pd.DataFrame(apps)
            st.dataframe(df)

    elif menu == "Update Application status":
        with st.form("update_app_form"):
            app_id = st.number_input("Application id", step=1)
            decision = st.selectbox("Decision", ("Approve (A)", "Reject (R)"))
            remarks = st.text_area("remarks")
            submitted = st.form_submit_button("Update")

        if submitted:
            code = 'A' if decision.startswith('Approve') else 'R'
            admin_logic.update_application_status(int(app_id), code, remarks)
            st.success("Application updated")

    elif menu == "Logout":
        st.subheader("Logout")

        with st.form("logout_form"):
            st.write("Are you sure you want to logout?")
            submitted = st.form_submit_button("Logout")

        if submitted:
            st.session_state.pop('admin_logged_in', None)
            st.session_state.page = None
            st.success("Logout Successfully! Thanks for using Employee Payroll System.")


def page_employee_login():
    st.subheader("Employee Login")

    with st.form("employee_login_form"):
        emp_id = st.text_input("Employee id")
        emp_pass = st.text_input("password", type='password')
        submitted = st.form_submit_button("Login")

    if submitted:
        try:
            if int(emp_id) in st.session_state.employee_id_password and \
               st.session_state.employee_id_password[int(emp_id)] == emp_pass:

                st.session_state.emp_logged_in = int(emp_id)
                st.session_state.page = 'emp_panel'
            else:
                st.error("Employee id Not Found or Wrong password")

        except ValueError:
            st.error("Employee id should be numeric")


def page_employee_panel():
    st.subheader(f"Employee Panel — id {st.session_state.get('emp_logged_in')}")

    choice = st.selectbox("Choose:", [
        "View Personal Details",
        "View salary Report",
        "Change password",
        "Apply for leave/Application",
        "View applications",
        "Mark attendance",
        "View attendance",
        "Logout"
    ])

    emp_id = st.session_state.get('emp_logged_in')

    if choice == "View Personal Details":
        row = emp_logic.View_Details(emp_id)

        if row:
            for key, value in row.items():
                if key != "password":
                    st.write(f"**{key}:** {value}")
        else:
            st.error("Employee id not found")

    elif choice == "View salary Report":
        res = emp_logic.Calculate_salary(emp_id)

        if res:
            for k, v in res.items():
                st.write(f"**{k}:** {v}")
        else:
            st.error("Employee id not found")

    elif choice == "Change password":
        with st.form("change_pass_form"):
            old = st.text_input("Old password", type='password')
            new = st.text_input("New password", type='password')
            submitted = st.form_submit_button("Change password")

        if submitted:
            ok = emp_logic.Change_Pass_Emp(emp_id, old, new)

            if ok:
                st.success("password Updated Successfully")
                refresh_credentials()
            else:
                st.error("Wrong old password")

    elif choice == "Apply for leave/Application":
        with st.form("apply_form"):
            app_type = st.selectbox("Application Type", ("Leave", "Other"))
            desc = st.text_area("description")
            submitted = st.form_submit_button("Submit Application")

        if submitted:
            emp_logic.apply_application(emp_id, app_type, desc)
            st.success("Application submitted successfully")

    elif choice == "View applications":
        apps = emp_logic.view_applications_status(emp_id)

        if not apps:
            st.info("No applications found")
        else:
            df = pd.DataFrame(apps)
            st.dataframe(df)

    elif choice == "Mark attendance":
        if st.button("Mark attendance"):
            ok = emp_logic.mark_attendance(emp_id)

            if ok:
                st.success("attendance marked successfully")
            else:
                st.warning("attendance already marked for today")

    elif choice == "View attendance":
        data = emp_logic.view_attendance(emp_id)

        if not data:
            st.info("No attendance record found")
        else:
            df = pd.DataFrame(data)
            st.dataframe(df)

    elif choice == "Logout":
        st.session_state.pop('emp_logged_in', None)
        st.session_state.page = None
        st.write("Logout Successfully! Thanks for using Employee Payroll System ")


if st.session_state.page == 'register':
    page_register()

elif st.session_state.page == 'admin_login':
    page_admin_login()

elif st.session_state.page == 'admin_panel':
    if st.session_state.get('admin_logged_in'):
        page_admin_panel()
    else:
        st.warning("Please login as admin first")
        page_admin_login()

elif st.session_state.page == 'emp_login':
    page_employee_login()

elif st.session_state.page == 'emp_panel':
    if st.session_state.get('emp_logged_in'):
        page_employee_panel()
    else:
        st.warning("Please login as employee first")
        page_employee_login()

elif st.session_state.page == 'exit':
    st.balloons()
    st.success("Thank you for using Employee Payroll System. You can close this tab.")

else:
    st.info("Choose an option from above to get started.")



