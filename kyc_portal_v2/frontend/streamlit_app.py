import streamlit as st
import requests

API = "http://localhost:5000"
st.set_page_config(page_title="KYC Portal", layout="wide")

if "page" not in st.session_state:
    st.session_state.page = "login"

if st.session_state.page == "register":
    st.title("📝 Register")
    u = st.text_input("Username")
    e = st.text_input("Email")
    p = st.text_input("Password", type="password")
    c = st.text_input("Confirm Password", type="password")

    if st.button("Register"):
        r = requests.post(f"{API}/register", data={
            "username": u, "email": e, "password": p, "confirm": c
        })
        if r.status_code == 200:
            st.success("Registered successfully")
            st.session_state.page = "login"
        else:
            st.error(r.json()["error"])

    st.button("Back to Login", on_click=lambda: st.session_state.update({"page": "login"}))

elif "user_id" not in st.session_state:
    st.title("🔐 Login")
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        r = requests.post(f"{API}/login", data={"username": u, "password": p})
        if r.status_code == 200:
            st.session_state.user_id = r.json()["user_id"]
        else:
            st.error("Invalid credentials")

    st.button("New user? Register", on_click=lambda: st.session_state.update({"page": "register"}))

else:
    uid = st.session_state.user_id
    s = requests.get(f"{API}/status/{uid}").json()

    st.title("📊 KYC Dashboard")
    st.progress(s["percent"] / 100)
    st.write(f"Completion: {s['percent']}%")

    for d in s["documents"]:
        col1, col2, col3 = st.columns([3,2,3])
        col1.write(d["doc"])
        col2.success("✔ Verified") if d["status"] == "VERIFIED" else col2.warning("Pending")

        if d["status"] == "PENDING":
            f = col3.file_uploader(d["doc"], type=["pdf", "jpg", "png"])
            if f:
                res = requests.post(
                    f"{API}/upload",
                    data={"user_id": uid, "doc_type": d["doc"]},
                    files={"file": f}
                )
                st.success("Uploaded successfully")
                st.json(res.json())
                st.rerun()
        else:
            prev = requests.get(f"{API}/preview/{uid}/{d['doc']}").json()
            col3.write(prev)

    if s["percent"] == 100:
        st.success("All documents verified")
        st.button("Next")
