import streamlit as st
import sqlite3
import mysql.connector
import pandas as pd

# ---------------- PAGE SETTINGS ----------------

st.set_page_config(
    page_title="Gym Management System",
    page_icon="G",
    layout="wide"
)

st.title("Gym Management System")
st.write("Add, view, update and delete gym member details.")

# ---------------- DATABASE SETTINGS ----------------

st.sidebar.header("Database Connection")

db_type = st.sidebar.selectbox(
    "Choose database",
    ["MySQL", "SQLite"]
)

# These details match the MySQL database used in Lab 9.
# Enter your own password in the sidebar. Do not store it in this file.
mysql_host = "localhost"
mysql_user = "root"
mysql_password = "SPrachitha@1307"

if db_type == "MySQL":
    mysql_host = st.sidebar.text_input("MySQL Host", "localhost")
    mysql_user = st.sidebar.text_input("MySQL Username", "root")
    mysql_password = st.sidebar.text_input(
        "MySQL Password", type="password"
    )

DATABASE_NAME = "gym"
TABLE_NAME = "members"


# ---------------- DATABASE CONNECTION ----------------

def connect_db():
    """Connect to the selected database."""

    if db_type == "SQLite":
        con = sqlite3.connect("gym.db")
        con.row_factory = sqlite3.Row
        return con

    # Connect to MySQL database created in Lab 9.
    return mysql.connector.connect(
        host=mysql_host,
        user=mysql_user,
        password=mysql_password,
        database=DATABASE_NAME
    )


# ---------------- CREATE TABLE ----------------

def setup_database():
    """Create the database table if it is not already present."""

    con = None
    cur = None
    temp_con = None
    temp_cur = None

    try:
        if db_type == "MySQL":
            # First connect without selecting a database.
            temp_con = mysql.connector.connect(
                host=mysql_host,
                user=mysql_user,
                password=mysql_password
            )
            temp_cur = temp_con.cursor()
            temp_cur.execute(
                "CREATE DATABASE IF NOT EXISTS gym"
            )
            temp_con.commit()
            temp_cur.close()
            temp_cur = None
            temp_con.close()
            temp_con = None

        con = connect_db()
        cur = con.cursor()

        if db_type == "SQLite":
            cur.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    phone TEXT NOT NULL,
                    gender TEXT NOT NULL,
                    membership TEXT NOT NULL,
                    trainer TEXT NOT NULL,
                    fee REAL NOT NULL,
                    duration INTEGER NOT NULL
                )
            """)
        else:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS members (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(50) NOT NULL,
                    age INT NOT NULL,
                    phone VARCHAR(15) NOT NULL,
                    gender VARCHAR(10) NOT NULL,
                    membership VARCHAR(30) NOT NULL,
                    trainer VARCHAR(50) NOT NULL,
                    fee FLOAT NOT NULL,
                    duration INT NOT NULL
                )
            """)

        con.commit()
        return True

    except Exception as e:
        if con:
            con.rollback()
        st.error("Could not connect to the database: " + str(e))
        return False

    finally:
        if temp_cur:
            temp_cur.close()
        if temp_con:
            temp_con.close()
        if cur:
            cur.close()
        if con:
            con.close()


# ---------------- COMMON QUERY FUNCTION ----------------

def run_query(query, values=(), fetch=False):
    """Run a parameterized SQL query and close the connection."""

    con = None
    cur = None

    try:
        con = connect_db()

        if db_type == "SQLite":
            cur = con.cursor()
        else:
            cur = con.cursor(dictionary=True)

        cur.execute(query, values)

        if fetch:
            rows = cur.fetchall()

            if db_type == "SQLite":
                rows = [dict(row) for row in rows]

            return rows

        affected_rows = cur.rowcount
        con.commit()
        return affected_rows

    except Exception as e:
        if con:
            con.rollback()
        st.error("Database operation failed: " + str(e))
        return None

    finally:
        if cur:
            cur.close()
        if con:
            con.close()


# Use the correct placeholder for the selected database.
if db_type == "SQLite":
    mark = "?"
else:
    mark = "%s"


# ---------------- CREATE MEMBER ----------------

def add_member(name, age, phone, gender, membership, trainer, fee, duration):
    query = f"""
        INSERT INTO members
        (name, age, phone, gender, membership, trainer, fee, duration)
        VALUES ({mark}, {mark}, {mark}, {mark},
                {mark}, {mark}, {mark}, {mark})
    """

    values = (
        name, age, phone, gender,
        membership, trainer, fee, duration
    )

    return run_query(query, values)


# ---------------- READ MEMBERS ----------------

def get_members():
    query = "SELECT * FROM members ORDER BY id"
    return run_query(query, fetch=True)


# ---------------- SEARCH MEMBERS ----------------

def search_members(keyword, membership):
    query = "SELECT * FROM members WHERE 1=1"
    values = []

    if keyword:
        query += f" AND (name LIKE {mark} OR phone LIKE {mark})"
        values.extend(["%" + keyword + "%", "%" + keyword + "%"])

    if membership != "All":
        query += f" AND membership = {mark}"
        values.append(membership)

    query += " ORDER BY id"
    return run_query(query, tuple(values), fetch=True)


# ---------------- UPDATE MEMBER ----------------

def update_member(member_id, name, age, phone, gender,
                  membership, trainer, fee, duration):

    query = f"""
        UPDATE members
        SET name = {mark},
            age = {mark},
            phone = {mark},
            gender = {mark},
            membership = {mark},
            trainer = {mark},
            fee = {mark},
            duration = {mark}
        WHERE id = {mark}
    """

    values = (
        name, age, phone, gender,
        membership, trainer, fee, duration, member_id
    )

    return run_query(query, values)


# ---------------- DELETE MEMBER ----------------

def remove_member(member_id):
    query = f"DELETE FROM members WHERE id = {mark}"
    return run_query(query, (member_id,))


# ---------------- INPUT VALIDATION ----------------

def valid_member_details(name, phone, fee):
    if not name.strip():
        return "Please enter the member name."

    if not phone.isdigit() or len(phone) < 10 or len(phone) > 15:
        return "Enter a valid phone number (10 to 15 digits)."

    if fee <= 0:
        return "Membership fee must be greater than zero."

    return None


# ---------------- CONNECT TO DATABASE ----------------

if db_type == "SQLite":
    connected = setup_database()
else:
    connected = False

    if st.sidebar.button("Connect to MySQL"):
        if setup_database():
            st.session_state["mysql_connected"] = True
        else:
            st.session_state["mysql_connected"] = False

    connected = st.session_state.get("mysql_connected", False)


# ---------------- STREAMLIT PAGES ----------------

if connected:
    st.sidebar.success(db_type + " connected")

    page = st.sidebar.radio(
        "Navigation",
        [
            "Dashboard",
            "Add Member",
            "View Members",
            "Update Member",
            "Delete Member"
        ]
    )

    members = get_members()
    if members is None:
        members = []

    # ---------------- DASHBOARD ----------------

    if page == "Dashboard":
        st.subheader("Gym Overview")

        total_members = len(members)
        total_fees = sum(float(m["fee"]) for m in members)
        yearly_members = sum(
            1 for m in members if m["membership"] == "Yearly"
        )

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Members", total_members)
        col2.metric("Yearly Members", yearly_members)
        col3.metric("Total Membership Fees", f"₹{total_fees:,.2f}")

        st.divider()
        st.subheader("Member List")

        if members:
            st.dataframe(
                pd.DataFrame(members),
                use_container_width=True,
                hide_index=True
            )
        else:
            st.info("There are no members yet. Add your first member.")

    # ---------------- ADD MEMBER ----------------

    elif page == "Add Member":
        st.subheader("Add a New Gym Member")

        with st.form("add_member_form"):
            name = st.text_input("Member Name")
            age = st.number_input(
                "Age", min_value=1, max_value=100, value=20
            )
            phone = st.text_input("Phone Number")
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            membership = st.selectbox(
                "Membership Plan", ["Monthly", "Quarterly", "Yearly"]
            )
            trainer = st.text_input("Trainer Name")
            fee = st.number_input(
                "Membership Fee (₹)", min_value=0.0, step=500.0
            )
            duration = st.selectbox(
                "Duration (Months)", [1, 3, 12]
            )

            submitted = st.form_submit_button(
                "Save Member", use_container_width=True
            )

        if submitted:
            error = valid_member_details(name, phone, fee)

            if error:
                st.error(error)
            elif not trainer.strip():
                st.error("Please enter the trainer name.")
            else:
                result = add_member(
                    name.strip(), int(age), phone, gender,
                    membership, trainer.strip(), fee, int(duration)
                )

                if result is not None and result > 0:
                    st.success("Member added successfully!")
                    st.rerun()

    # ---------------- VIEW MEMBERS ----------------

    elif page == "View Members":
        st.subheader("Gym Member Records")

        col1, col2 = st.columns(2)
        with col1:
            keyword = st.text_input("Search by name or phone")
        with col2:
            selected_plan = st.selectbox(
                "Filter by membership",
                ["All", "Monthly", "Quarterly", "Yearly"]
            )

        records = search_members(keyword, selected_plan)

        if records:
            st.success(f"{len(records)} member(s) found.")
            st.dataframe(
                pd.DataFrame(records),
                use_container_width=True,
                hide_index=True
            )
        elif records is not None:
            st.info("No matching members found.")

    # ---------------- UPDATE MEMBER ----------------

    elif page == "Update Member":
        st.subheader("Update Member Details")

        if members:
            member_ids = [int(m["id"]) for m in members]

            selected_id = st.selectbox(
                "Choose Member ID", member_ids
            )

            selected_member = next(
                m for m in members if int(m["id"]) == selected_id
            )

            with st.form("update_member_form"):
                name = st.text_input(
                    "Member Name", value=selected_member["name"]
                )
                age = st.number_input(
                    "Age", min_value=1, max_value=100,
                    value=int(selected_member["age"])
                )
                phone = st.text_input(
                    "Phone Number", value=selected_member["phone"]
                )
                gender_options = ["Male", "Female", "Other"]
                current_gender = selected_member["gender"]
                gender = st.selectbox(
                    "Gender",
                    gender_options,
                    index=gender_options.index(current_gender)
                    if current_gender in gender_options else 0
                )
                plan_options = ["Monthly", "Quarterly", "Yearly"]
                current_plan = selected_member["membership"]
                membership = st.selectbox(
                    "Membership Plan",
                    plan_options,
                    index=plan_options.index(current_plan)
                    if current_plan in plan_options else 0
                )
                trainer = st.text_input(
                    "Trainer Name", value=selected_member["trainer"]
                )
                fee = st.number_input(
                    "Membership Fee (₹)",
                    min_value=0.0,
                    value=float(selected_member["fee"]),
                    step=500.0
                )
                duration_options = [1, 3, 12]
                current_duration = int(selected_member["duration"])
                duration = st.selectbox(
                    "Duration (Months)",
                    duration_options,
                    index=duration_options.index(current_duration)
                    if current_duration in duration_options else 0
                )

                submitted = st.form_submit_button(
                    "Update Member", use_container_width=True
                )

            if submitted:
                error = valid_member_details(name, phone, fee)

                if error:
                    st.error(error)
                elif not trainer.strip():
                    st.error("Please enter the trainer name.")
                else:
                    result = update_member(
                        selected_id, name.strip(), int(age), phone,
                        gender, membership, trainer.strip(), fee,
                        int(duration)
                    )

                    if result is not None:
                        if result > 0:
                            st.success("Member details updated.")
                        else:
                            st.info("No changes were made.")
                        st.rerun()
        else:
            st.info("There are no members to update.")

    # ---------------- DELETE MEMBER ----------------

    elif page == "Delete Member":
        st.subheader("Delete a Gym Member")

        if members:
            member_ids = [int(m["id"]) for m in members]

            selected_id = st.selectbox(
                "Choose Member ID to delete", member_ids
            )

            selected_member = next(
                m for m in members if int(m["id"]) == selected_id
            )

            st.write("**Member Name:**", selected_member["name"])
            st.write("**Phone:**", selected_member["phone"])
            st.write("**Membership:**", selected_member["membership"])
            st.write("**Trainer:**", selected_member["trainer"])

            confirm = st.checkbox(
                "I confirm that I want to delete this member."
            )

            if st.button("Delete Member", type="primary"):
                if confirm:
                    result = remove_member(selected_id)

                    if result is not None:
                        if result > 0:
                            st.success("Member deleted successfully.")
                        else:
                            st.warning("Member record was not found.")
                        st.rerun()
                else:
                    st.warning("Please confirm before deleting.")
        else:
            st.info("There are no members to delete.")

else:
    if db_type == "MySQL":
        st.info(
            "Enter your MySQL login details in the sidebar "
            "and click Connect to MySQL."
        )
