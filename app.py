import streamlit as st
import pandas as pd
from datetime import date
from database import Database
from streamlit_option_menu import option_menu


st.set_page_config(
    page_title="User Management System",
    page_icon="👤",
    layout="wide"
)


st.markdown("""
<style>
/* Hide Streamlit default UI */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
button[kind="header"] {display: none !important;}

:root {
    --bg-main: #F4F8FF;
    --bg-card: #FFFFFF;
    --primary: #2563EB;
    --primary-dark: #1D4ED8;
    --secondary: #0EA5E9;
    --text-main: #0F172A;
    --text-muted: #475569;
    --border: #DBEAFE;
}

@media (prefers-color-scheme: dark) {
    :root {
        --bg-main: #020617;
        --bg-card: #0F172A;
        --primary: #60A5FA;
        --primary-dark: #3B82F6;
        --secondary: #38BDF8;
        --text-main: #F8FAFC;
        --text-muted: #CBD5E1;
        --border: #1E3A8A;
    }
}

.stApp {
    background: linear-gradient(135deg, var(--bg-main), #EAF3FF);
    color: var(--text-main);
}

@media (prefers-color-scheme: dark) {
    .stApp {
        background: linear-gradient(135deg, #020617, #0F172A);
    }
}

.main-title {
    text-align: center;
    color: var(--primary);
    font-size: 42px;
    font-weight: 800;
    margin-top: 10px;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: var(--text-muted);
    font-size: 17px;
    margin-bottom: 25px;
}

.section-card {
    background-color: var(--bg-card);
    padding: 25px;
    border-radius: 18px;
    border: 1px solid var(--border);
    box-shadow: 0px 8px 25px rgba(37, 99, 235, 0.12);
    margin-bottom: 20px;
}

.stButton > button {
    background: linear-gradient(135deg, var(--primary), var(--secondary));
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1rem;
    font-weight: 700;
}

.stButton > button:hover {
    background: linear-gradient(135deg, var(--primary-dark), var(--primary));
    color: white;
    border: none;
}

[data-testid="stDataFrame"] {
    border-radius: 14px;
    overflow: hidden;
    border: 1px solid var(--border);
}

.footer {
    text-align: center;
    color: var(--text-muted);
    margin-top: 35px;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def get_database():
    return Database()


try:
    db = get_database()
except Exception as e:
    st.error(str(e))
    st.stop()


def validate_user(first_name, last_name, birth_date, birth_place, phone):
    if not first_name.strip() or not last_name.strip() or not birth_place.strip() or not phone.strip():
        return False, "All fields are required."

    if not phone.isdigit():
        return False, "Phone number must contain only digits."

    if len(phone) < 8:
        return False, "Phone number must contain at least 8 digits."

    return True, "Valid data."


def users_to_dataframe(users):
    data = []

    for user in users:
        data.append({
            "ID": str(user["_id"]),
            "First Name": user.get("first_name", ""),
            "Last Name": user.get("last_name", ""),
            "Birth Date": user.get("birth_date", ""),
            "Birth Place": user.get("birth_place", ""),
            "Phone Number": user.get("phone", "")
        })

    return pd.DataFrame(data)


st.markdown(
    '<div class="main-title">👤 Advanced User Management System</div>',
    unsafe_allow_html=True
)

selected = option_menu(
    menu_title=None,
    options=["Add User", "Display Users", "Search User", "Update User", "Delete User"],
    icons=["person-plus", "table", "search", "pencil-square", "trash"],
    menu_icon="cast",
    default_index=0,
    orientation="horizontal",
    styles={
        "container": {
            "padding": "8px",
            "background-color": "#FFFFFF",
            "border-radius": "16px",
            "box-shadow": "0px 4px 16px rgba(37,99,235,0.18)",
            "border": "1px solid #DBEAFE"
        },
        "icon": {
            "color": "#2563EB",
            "font-size": "18px"
        },
        "nav-link": {
            "font-size": "15px",
            "font-weight": "600",
            "text-align": "center",
            "margin": "3px",
            "--hover-color": "#DBEAFE",
            "border-radius": "12px",
            "color": "#0F172A"
        },
        "nav-link-selected": {
            "background-color": "#2563EB",
            "color": "white"
        },
    }
)


st.write("")


if selected == "Add User":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("➕ Add New User")

    col1, col2 = st.columns(2)

    with col1:
        first_name = st.text_input("👤 First Name")
        birth_date = st.date_input("🎂 Birth Date", value=date(2000, 1, 1))
        phone = st.text_input("📞 Phone Number")

    with col2:
        last_name = st.text_input("👥 Last Name")
        birth_place = st.text_input("📍 Birth Place")

    if st.button("✅ Add User", use_container_width=True):
        birth_date_str = birth_date.strftime("%Y-%m-%d")

        is_valid, message = validate_user(
            first_name,
            last_name,
            birth_date_str,
            birth_place,
            phone
        )

        if is_valid:
            user = {
                "first_name": first_name.strip(),
                "last_name": last_name.strip(),
                "birth_date": birth_date_str,
                "birth_place": birth_place.strip(),
                "phone": phone.strip()
            }

            success, msg = db.add_user(user)

            if success:
                st.success(msg)
            else:
                st.error(msg)
        else:
            st.error(message)

    st.markdown('</div>', unsafe_allow_html=True)


elif selected == "Display Users":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("📋 Display All Users")

    users = db.get_all_users()

    if users:
        df = users_to_dataframe(users)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.warning("No users found.")

    st.markdown('</div>', unsafe_allow_html=True)


elif selected == "Search User":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("🔍 Search User")

    keyword = st.text_input(
        "Search by first name, last name, birth date, birth place, or phone number"
    )

    if keyword:
        users = db.search_users(keyword)

        if users:
            df = users_to_dataframe(users)
            st.success(f"{len(users)} result(s) found.")
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.warning("No matching users found.")

    st.markdown('</div>', unsafe_allow_html=True)


elif selected == "Update User":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("✏️ Update User")

    users = db.get_all_users()

    if users:
        user_options = {
            f"{user.get('first_name', '')} {user.get('last_name', '')} - {user.get('phone', '')}":
            str(user["_id"])
            for user in users
        }

        selected_user_label = st.selectbox(
            "Select a user to update",
            list(user_options.keys())
        )

        selected_user_id = user_options[selected_user_label]

        selected_user = next(
            user for user in users if str(user["_id"]) == selected_user_id
        )

        col1, col2 = st.columns(2)

        with col1:
            new_first_name = st.text_input(
                "👤 First Name",
                value=selected_user.get("first_name", "")
            )

            old_birth_date = pd.to_datetime(
                selected_user.get("birth_date", "2000-01-01")
            ).date()

            new_birth_date = st.date_input(
                "🎂 Birth Date",
                value=old_birth_date
            )

            new_phone = st.text_input(
                "📞 Phone Number",
                value=selected_user.get("phone", "")
            )

        with col2:
            new_last_name = st.text_input(
                "👥 Last Name",
                value=selected_user.get("last_name", "")
            )

            new_birth_place = st.text_input(
                "📍 Birth Place",
                value=selected_user.get("birth_place", "")
            )

        if st.button("💾 Save Changes", use_container_width=True):
            birth_date_str = new_birth_date.strftime("%Y-%m-%d")

            is_valid, message = validate_user(
                new_first_name,
                new_last_name,
                birth_date_str,
                new_birth_place,
                new_phone
            )

            if is_valid:
                updated_user = {
                    "first_name": new_first_name.strip(),
                    "last_name": new_last_name.strip(),
                    "birth_date": birth_date_str,
                    "birth_place": new_birth_place.strip(),
                    "phone": new_phone.strip()
                }

                success, msg = db.update_user(selected_user_id, updated_user)

                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.error(message)

    else:
        st.warning("No users available to update.")

    st.markdown('</div>', unsafe_allow_html=True)


elif selected == "Delete User":
    st.markdown('<div class="section-card">', unsafe_allow_html=True)
    st.subheader("🗑️ Delete User")

    users = db.get_all_users()

    if users:
        user_options = {
            f"{user.get('first_name', '')} {user.get('last_name', '')} - {user.get('phone', '')}":
            str(user["_id"])
            for user in users
        }

        selected_user_label = st.selectbox(
            "Select a user to delete",
            list(user_options.keys())
        )

        selected_user_id = user_options[selected_user_label]

        st.warning(f"Selected user: {selected_user_label}")

        confirm = st.checkbox("I confirm that I want to delete this user permanently.")

        if st.button("🗑️ Delete User", use_container_width=True):
            if confirm:
                success, msg = db.delete_user(selected_user_id)

                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
            else:
                st.error("Please confirm deletion first.")

    else:
        st.warning("No users available to delete.")

    st.markdown('</div>', unsafe_allow_html=True)


st.markdown(
    '<div class="footer">Developed with Python, Streamlit and MongoDB</div>',
    unsafe_allow_html=True
)