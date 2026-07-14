"""
Hospital Management System
A mini Python project built with Streamlit + SQLite.

Run with:
    streamlit run app.py
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import os
import sys

# Check if database.py exists in the current project folder
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.append(current_dir)

database_file = os.path.join(current_dir, "database.py")

if not os.path.exists(database_file):
    raise FileNotFoundError(
        "\nERROR: 'database.py' was not found.\n"
        "Create a file named 'database.py' in the same folder as 'app.py', "
        "or change the import statement to the correct module name."
    )


import database as db

# ---------------------------------------------------------
# Page config & DB init
# ---------------------------------------------------------
st.set_page_config(
    page_title="Hospital Management System",
    page_icon="🏥",
    layout="wide",
)

db.init_db()
db.seed_sample_data()   # loads demo data only if tables are empty

# ---------------------------------------------------------
# Sidebar navigation
# ---------------------------------------------------------
st.sidebar.title("🏥 HMS Navigation")
menu = st.sidebar.radio(
    "Go to",
    ["Dashboard", "Patients", "Doctors", "Appointments", "Billing"],
)

st.sidebar.markdown("---")
st.sidebar.info("Mini Project: Hospital Management System\nBuilt with Python, Streamlit & SQLite")

# ===========================================================
# 1. DASHBOARD
# ===========================================================
if menu == "Dashboard":
    st.title("🏥 Hospital Management System")
    st.subheader("Admin Dashboard")

    stats = db.get_stats()

    col1, col2, col3, col4, col5 = st.columns(5)
    col1.metric("Total Patients", stats["total_patients"])
    col2.metric("Currently Admitted", stats["admitted"])
    col3.metric("Total Doctors", stats["total_doctors"])
    col4.metric("Upcoming Appointments", stats["upcoming_appts"])
    col5.metric("Total Revenue (₹)", f'{stats["total_revenue"]:,.0f}')

    st.markdown("---")

    chart_col1, chart_col2 = st.columns(2)

    # Chart 1: Patients by disease
    patients = db.get_patients()
    if patients:
        df_patients = pd.DataFrame(
            patients,
            columns=["ID", "Name", "Age", "Gender", "Phone", "Address",
                     "Disease", "Admit Date", "Status"],
        )
        with chart_col1:
            st.markdown("#### Patients by Disease")
            disease_counts = df_patients["Disease"].value_counts().reset_index()
            disease_counts.columns = ["Disease", "Count"]
            fig1 = px.bar(disease_counts, x="Disease", y="Count", color="Disease",
                          text="Count")
            fig1.update_layout(showlegend=False, height=350)
            st.plotly_chart(fig1, use_container_width=True)

        with chart_col2:
            st.markdown("#### Patient Status Split")
            status_counts = df_patients["Status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            fig2 = px.pie(status_counts, names="Status", values="Count", hole=0.45)
            fig2.update_layout(height=350)
            st.plotly_chart(fig2, use_container_width=True)
    else:
        st.info("No patient data yet. Add patients from the Patients tab.")

    # Chart 2: Doctor specialization distribution
    doctors = db.get_doctors()
    if doctors:
        df_doctors = pd.DataFrame(
            doctors, columns=["ID", "Name", "Specialization", "Phone", "Experience", "Fee"]
        )
        st.markdown("#### Doctors by Specialization")
        spec_counts = df_doctors["Specialization"].value_counts().reset_index()
        spec_counts.columns = ["Specialization", "Count"]
        fig3 = px.bar(spec_counts, x="Specialization", y="Count", color="Specialization", text="Count")
        fig3.update_layout(showlegend=False, height=320)
        st.plotly_chart(fig3, use_container_width=True)

    # Recent appointments table
    st.markdown("#### Recent Appointments")
    appts = db.get_appointments()
    if appts:
        df_appts = pd.DataFrame(
            appts,
            columns=["ID", "Patient", "Doctor", "Date", "Time", "Reason", "Status"],
        )
        st.dataframe(df_appts.head(5), use_container_width=True, hide_index=True)
    else:
        st.info("No appointments booked yet.")

# ===========================================================
# 2. PATIENTS
# ===========================================================
elif menu == "Patients":
    st.title("🧑‍⚕️ Patient Management")

    tab1, tab2 = st.tabs(["➕ Add Patient", "📋 View / Manage Patients"])

    with tab1:
        with st.form("add_patient_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name = c1.text_input("Full Name*")
            age = c2.number_input("Age*", min_value=0, max_value=120, step=1)

            c3, c4 = st.columns(2)
            gender = c3.selectbox("Gender*", ["Male", "Female", "Other"])
            phone = c4.text_input("Phone Number")

            address = st.text_input("Address")
            disease = st.text_input("Disease / Reason for Admission")

            submitted = st.form_submit_button("Register Patient")
            if submitted:
                if name.strip() == "":
                    st.error("Patient name is required.")
                else:
                    db.add_patient(name, age, gender, phone, address, disease)
                    st.success(f"Patient '{name}' registered successfully!")
                    st.rerun()

    with tab2:
        patients = db.get_patients()
        if patients:
            df = pd.DataFrame(
                patients,
                columns=["ID", "Name", "Age", "Gender", "Phone", "Address",
                         "Disease", "Admit Date", "Status"],
            )
            search = st.text_input("🔍 Search by name")
            if search:
                df = df[df["Name"].str.contains(search, case=False, na=False)]
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("##### Update Patient Status / Discharge")
            c1, c2, c3 = st.columns([2, 2, 1])
            pid = c1.selectbox("Select Patient ID", df["ID"].tolist())
            new_status = c2.selectbox("New Status", ["Admitted", "Discharged"])
            if c3.button("Update Status"):
                db.update_patient_status(pid, new_status)
                st.success(f"Patient {pid} status updated to {new_status}")
                st.rerun()

            st.markdown("##### Remove a Patient Record")
            c1, c2 = st.columns([3, 1])
            del_id = c1.selectbox("Select Patient ID to delete", df["ID"].tolist(), key="del_patient")
            if c2.button("Delete Patient", type="primary"):
                db.delete_patient(del_id)
                st.warning(f"Patient {del_id} deleted.")
                st.rerun()
        else:
            st.info("No patients registered yet.")

# ===========================================================
# 3. DOCTORS
# ===========================================================
elif menu == "Doctors":
    st.title("👨‍⚕️ Doctor Management")

    tab1, tab2 = st.tabs(["➕ Add Doctor", "📋 View / Manage Doctors"])

    with tab1:
        with st.form("add_doctor_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            name = c1.text_input("Doctor Name*")
            specialization = c2.text_input("Specialization*")

            c3, c4 = st.columns(2)
            phone = c3.text_input("Phone Number")
            experience = c4.number_input("Experience (years)", min_value=0, max_value=60, step=1)

            fee = st.number_input("Consultation Fee (₹)", min_value=0.0, step=50.0)

            submitted = st.form_submit_button("Add Doctor")
            if submitted:
                if name.strip() == "" or specialization.strip() == "":
                    st.error("Doctor name and specialization are required.")
                else:
                    db.add_doctor(name, specialization, phone, experience, fee)
                    st.success(f"Doctor '{name}' added successfully!")
                    st.rerun()

    with tab2:
        doctors = db.get_doctors()
        if doctors:
            df = pd.DataFrame(
                doctors, columns=["ID", "Name", "Specialization", "Phone", "Experience (yrs)", "Fee (₹)"]
            )
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("##### Remove a Doctor")
            c1, c2 = st.columns([3, 1])
            del_id = c1.selectbox("Select Doctor ID to delete", df["ID"].tolist())
            if c2.button("Delete Doctor", type="primary"):
                db.delete_doctor(del_id)
                st.warning(f"Doctor {del_id} deleted.")
                st.rerun()
        else:
            st.info("No doctors added yet.")

# ===========================================================
# 4. APPOINTMENTS
# ===========================================================
elif menu == "Appointments":
    st.title("📅 Appointment Management")

    patients = db.get_patients()
    doctors = db.get_doctors()

    tab1, tab2 = st.tabs(["➕ Book Appointment", "📋 View Appointments"])

    with tab1:
        if not patients or not doctors:
            st.warning("Please add at least one patient and one doctor before booking.")
        else:
            patient_map = {f"{p[0]} - {p[1]}": p[0] for p in patients}
            doctor_map = {f"{d[0]} - {d[1]} ({d[2]})": d[0] for d in doctors}

            with st.form("book_appt_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                patient_choice = c1.selectbox("Select Patient", list(patient_map.keys()))
                doctor_choice = c2.selectbox("Select Doctor", list(doctor_map.keys()))

                c3, c4 = st.columns(2)
                appt_date = c3.date_input("Appointment Date")
                appt_time = c4.time_input("Appointment Time")

                reason = st.text_area("Reason for Visit")

                submitted = st.form_submit_button("Book Appointment")
                if submitted:
                    db.add_appointment(
                        patient_map[patient_choice],
                        doctor_map[doctor_choice],
                        str(appt_date),
                        str(appt_time),
                        reason,
                    )
                    st.success("Appointment booked successfully!")
                    st.rerun()

    with tab2:
        appts = db.get_appointments()
        if appts:
            df = pd.DataFrame(
                appts,
                columns=["ID", "Patient", "Doctor", "Date", "Time", "Reason", "Status"],
            )
            st.dataframe(df, use_container_width=True, hide_index=True)

            st.markdown("##### Update Appointment Status")
            c1, c2, c3 = st.columns([2, 2, 1])
            aid = c1.selectbox("Select Appointment ID", df["ID"].tolist())
            new_status = c2.selectbox("New Status", ["Scheduled", "Completed", "Cancelled"])
            if c3.button("Update"):
                db.update_appointment_status(aid, new_status)
                st.success(f"Appointment {aid} marked as {new_status}")
                st.rerun()
        else:
            st.info("No appointments booked yet.")

# ===========================================================
# 5. BILLING
# ===========================================================
elif menu == "Billing":
    st.title("💳 Billing & Invoices")

    patients = db.get_patients()

    tab1, tab2 = st.tabs(["🧾 Generate Bill", "📋 View Bills"])

    with tab1:
        if not patients:
            st.warning("Please register a patient first.")
        else:
            patient_map = {f"{p[0]} - {p[1]}": p[0] for p in patients}
            with st.form("bill_form", clear_on_submit=True):
                patient_choice = st.selectbox("Select Patient", list(patient_map.keys()))

                c1, c2 = st.columns(2)
                room_charges = c1.number_input("Room Charges (₹)", min_value=0.0, step=50.0)
                doctor_fee = c2.number_input("Doctor Fee (₹)", min_value=0.0, step=50.0)

                c3, c4 = st.columns(2)
                medicine_charges = c3.number_input("Medicine Charges (₹)", min_value=0.0, step=50.0)
                other_charges = c4.number_input("Other Charges (₹)", min_value=0.0, step=50.0)

                submitted = st.form_submit_button("Generate Bill")
                if submitted:
                    total = db.add_bill(
                        patient_map[patient_choice], room_charges, doctor_fee,
                        medicine_charges, other_charges,
                    )
                    st.success(f"Bill generated successfully! Total Amount: ₹{total:,.2f}")
                    st.rerun()

    with tab2:
        bills = db.get_bills()
        if bills:
            df = pd.DataFrame(
                bills,
                columns=["Bill ID", "Patient", "Room Charges", "Doctor Fee",
                         "Medicine Charges", "Other Charges", "Total (₹)", "Date"],
            )
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.metric("Total Revenue Collected (₹)", f'{df["Total (₹)"].sum():,.2f}')
        else:
            st.info("No bills generated yet.")
