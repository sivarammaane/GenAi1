import streamlit as st
import requests

API = "http://127.0.0.1:5000"

st.set_page_config(page_title="KYC Portal", layout="wide")


def to_api_doc(doc):
    """Convert doc name to URL-safe format"""
    return doc.replace(" ", "_")


# ---------------- LOGIN ----------------
if "user_id" not in st.session_state:
    st.title("🔐 KYC Portal Login")

    name = st.text_input("Full Name")
    email = st.text_input("Email")

    if st.button("Login"):
        if not name or not email:
            st.warning("Please enter name and email")
        else:
            res = requests.post(
                f"{API}/login",
                json={"name": name, "email": email}
            )

            if res.status_code == 200:
                st.session_state.user_id = res.json()["user_id"]
                st.rerun()
            else:
                st.error("Login failed")


# ---------------- DASHBOARD ----------------
else:
    user_id = st.session_state.user_id
    st.sidebar.success("✅ Logged In")

    status = requests.get(f"{API}/status/{user_id}").json()

    st.title("📊 KYC Dashboard")

    st.progress(status["percent"] / 100)
    st.write(f"**Completion:** {status['percent']}%")

    st.divider()

    for d in status["documents"]:
        col1, col2, col3 = st.columns([3, 2, 4])

        with col1:
            st.write(f"📄 **{d['doc']}**")

        with col2:
            if d["status"] == "VERIFIED":
                st.success("✔ VERIFIED")
            else:
                st.warning("⏳ PENDING")

        with col3:
            api_doc = to_api_doc(d["doc"])

            if d["status"] == "PENDING":
                if st.button(f"Upload {d['doc']}", key=d["doc"]):
                    res = requests.post(
                        f"{API}/upload",
                        json={
                            "user_id": user_id,
                            "doc_type": api_doc
                        }
                    )

                    if res.status_code == 200:
                        st.success("Uploaded & verified by AI")
                        st.json(res.json())
                        st.rerun()
                    else:
                        st.error("Upload failed")

            else:
                preview = requests.get(
                    f"{API}/preview/{user_id}/{api_doc}"
                ).json()

                st.write("**Extracted Data:**")
                st.json(preview)

    st.divider()

    if status["percent"] == 100:
        st.success("✅ All documents verified successfully")
        st.button("➡ Proceed to Next Step")
