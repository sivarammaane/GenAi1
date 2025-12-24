
import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode
import cv2
import time
from collections import deque

# ---------------- Page Config ----------------
st.set_page_config(page_title="KYC Video Verification")
st.title("📹 KYC Identity Verification")

# ---------------- Load Face Detector ----------------
face_cascade = cv2.CascadeClassifier(
    cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
)

# ---------------- Shared State ----------------
face_counts = deque(maxlen=30)  # rolling buffer for smoothing

# ---------------- Video Callback ----------------
def video_frame_callback(frame):
    img = frame.to_ndarray(format="bgr24")
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=6,
        minSize=(80, 80)
    )

    face_count = len(faces)
    face_counts.append(face_count)

    color = (0, 255, 0) if face_count == 1 else (0, 0, 255)

    for (x, y, w, h) in faces:
        cv2.rectangle(img, (x, y), (x + w, y + h), color, 3)

    cv2.putText(
        img,
        f"Live Face Count: {face_count}",
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        color,
        2,
    )

    return frame.from_ndarray(img, format="bgr24")

# ---------------- WebRTC Stream ----------------
webrtc_ctx = webrtc_streamer(
    key="kyc_stream",
    mode=WebRtcMode.SENDRECV,
    video_frame_callback=video_frame_callback,
    media_stream_constraints={"video": True, "audio": False},
    async_processing=True,
)

# ---------------- UI Placeholders ----------------
countdown_placeholder = st.empty()
result_placeholder = st.empty()
debug_placeholder = st.empty()

# ---------------- Verification Logic ----------------
if st.button("▶ Start 10-Second Verification"):

    if not webrtc_ctx.state.playing:
        st.warning("Please turn on your camera first.")
        st.stop()

    duration = 10
    start_time = time.time()

    fail_frames = 0
    total_checks = 0
    max_allowed_fails = 40  # tolerant to blinks & noise
    multiple_faces_detected = False

    while time.time() - start_time < duration:
        remaining = int(duration - (time.time() - start_time))
        countdown_placeholder.metric("⏳ Stay Still", f"{remaining}s")

        if len(face_counts) == 0:
            time.sleep(0.1)
            continue

        avg_faces = round(sum(face_counts) / len(face_counts))
        total_checks += 1

        if avg_faces > 1:
            multiple_faces_detected = True
            break
        elif avg_faces == 0:
            fail_frames += 1

        if fail_frames > max_allowed_fails:
            break

        debug_placeholder.info(
            f"Avg Faces: {avg_faces} | Missed Frames: {fail_frames}"
        )

        time.sleep(0.1)

    countdown_placeholder.empty()

    # ---------------- Final Result ----------------
    if multiple_faces_detected:
        result_placeholder.error("❌ FAILED: Multiple faces detected.")
    elif fail_frames > max_allowed_fails:
        result_placeholder.error(
            f"❌ FAILED: Face lost too many times ({fail_frames})."
        )
    else:
        result_placeholder.success("✅ PASSED: Identity verified successfully.")

    st.info(
        f"Debug Summary → Checks: {total_checks}, Missed Frames: {fail_frames}"
    )
