import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode
import whisper
import numpy as np
import queue
import ssl
import os
import openai

# # # Create an unverified SSL context to bypass the certificate error
# # if not os.environ.get('PYTHONHTTPSVERIFY', '') and getattr(ssl, '_create_unverified_context', None):
# #     ssl._create_default_https_context = ssl._create_unverified_context
# # # Load the tiny English model (cached so it doesn't reload every time)
# # @st.cache_resource
# # def load_whisper():
# #     return whisper.load_model("base.en")

# # model = load_whisper()

# # # Thread-safe queue to store audio frames
# # audio_queue = queue.Queue()

# # def audio_frame_callback(frame):
# #     # Convert PyAV frame to numpy array
# #     audio_data = frame.to_ndarray().flatten().astype(np.float32) / 32768.0
# #     audio_queue.put(audio_data)
# #     return frame

# # st.title("Live Video + Whisper Transcription")

# # webrtc_ctx = webrtc_streamer(
# #     key="speech-to-text",
# #     mode=WebRtcMode.SENDRECV,
# #     audio_frame_callback=audio_frame_callback,
# #     media_stream_constraints={"video": True, "audio": True},
# # )

# # # Container for transcription text
# # transcript_placeholder = st.empty()
# # full_transcript = ""

# # # Processing Loop
# # if webrtc_ctx.state.playing:
# #     while True:
# #         # Collect ~3 seconds of audio for a stable transcription
# #         audio_buffer = []
# #         while len(audio_buffer) < 50: # Adjust based on frame rate
# #             try:
# #                 data = audio_queue.get(timeout=1.0)
# #                 audio_buffer.append(data)
# #             except queue.Empty:
# #                 break
        
# #         if audio_buffer:
# #             concat_audio = np.concatenate(audio_buffer)
# #             # Transcribe the buffer
# #             result = model.transcribe(concat_audio, fp16=False)
# #             text = result['text'].strip()
            
# #             if text:
# #                 full_transcript += " " + text
# #                 transcript_placeholder.markdown(f"**Live Transcript:** {full_transcript}")

# # import streamlit as st
# # from streamlit_webrtc import webrtc_streamer, WebRtcMode
# # import whisper
# # import numpy as np
# # import queue
# # import cv2

# # import mediapipe as mp  # Must install with: pip install mediapipe

# # # --- MEDIAPIPE SETUP ---
# # # Import Face Mesh correctly
# # mp_face_mesh = mp.solutions.face_mesh
# # mp_drawing = mp.solutions.drawing_utils

# # face_mesh = mp_face_mesh.FaceMesh(
# #     static_image_mode=False,
# #     max_num_faces=1,
# #     refine_landmarks=True,
# #     min_detection_confidence=0.5,
# #     min_tracking_confidence=0.5
# # )

# # # Landmark indices for inner upper & lower lips
# # UPPER_LIP = 13
# # LOWER_LIP = 14

# # @st.cache_resource
# # def load_whisper():
# #     return whisper.load_model("tiny.en")

# # model = load_whisper()
# # audio_queue = queue.Queue()

# # def video_frame_callback(frame):
# #     img = frame.to_ndarray(format="bgr24")
# #     rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

# #     results = face_mesh.process(rgb)

# #     status_text = "Mouth Closed"
# #     color = (0, 0, 255)

# #     if results.multi_face_landmarks:
# #         for face_landmarks in results.multi_face_landmarks:
# #             # Get normalized landmark positions
# #             p_up = face_landmarks.landmark[UPPER_LIP]
# #             p_lo = face_landmarks.landmark[LOWER_LIP]

# #             # Distance between lip landmarks
# #             dist = np.sqrt(
# #                 (p_up.x - p_lo.x) ** 2 +
# #                 (p_up.y - p_lo.y) ** 2
# #             )

# #             if dist > 0.018:
# #                 status_text = "Lips Moving / Talking"
# #                 color = (0, 255, 0)

# #             # Optional: draw the mesh for visualization
# #             mp_drawing.draw_landmarks(
# #                 image=img,
# #                 landmark_list=face_landmarks,
# #                 connections=mp_face_mesh.FACEMESH_TESSELATION,
# #                 landmark_drawing_spec=None,
# #                 connection_drawing_spec=mp_drawing.DrawingSpec(
# #                     color=(0, 255, 255), thickness=1, circle_radius=1
# #                 )
# #             )

# #     cv2.putText(img, status_text, (20, 40),
# #                 cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)

# #     return frame.from_ndarray(img, format="bgr24")

# # def audio_frame_callback(frame):
# #     # Convert WebRTC audio frames to float PCM
# #     pcm = frame.to_ndarray().flatten().astype(np.float32) / 32768.0
# #     audio_queue.put(pcm)
# #     return frame

# # st.title("Lip-Sync Aware Whisper Transcription")

# # webrtc_ctx = webrtc_streamer(
# #     key="speech-to-text",
# #     mode=WebRtcMode.SENDRECV,
# #     audio_frame_callback=audio_frame_callback,
# #     video_frame_callback=video_frame_callback,
# #     media_stream_constraints={"video": True, "audio": True},
# #     async_processing=True,
# # )

# # transcript_placeholder = st.empty()
# # full_transcript = ""

# # if webrtc_ctx.state.playing:
# #     while True:
# #         audio_buffer = []
# #         while len(audio_buffer) < 50:
# #             try:
# #                 data = audio_queue.get(timeout=0.1)
# #                 audio_buffer.append(data)
# #             except queue.Empty:
# #                 break
        
# #         if audio_buffer:
# #             concat_audio = np.concatenate(audio_buffer)
# #             result = model.transcribe(concat_audio, fp16=False)
# #             text = result["text"].strip()
# #             if text:
# #                 full_transcript += " " + text
# #                 transcript_placeholder.markdown(f"**Live Transcript:** {full_transcript}")




# import streamlit as st
# from streamlit_webrtc import webrtc_streamer, WebRtcMode
# import whisper
# import numpy as np
# import queue
# import ssl
# import os

# # Create an unverified SSL context to bypass the certificate error
# if not os.environ.get('PYTHONHTTPSVERIFY', '') and getattr(ssl, '_create_unverified_context', None):
#     ssl._create_default_https_context = ssl._create_unverified_context
# # Load the tiny English model (cached so it doesn't reload every time)
# @st.cache_resource
# def load_whisper():
#     return whisper.load_model("tiny.en")

# model = load_whisper()

# # Thread-safe queue to store audio frames
# audio_queue = queue.Queue()

# def audio_frame_callback(frame):
#     # Convert PyAV frame to numpy array
#     audio_data = frame.to_ndarray().flatten().astype(np.float32) / 32768.0
#     audio_queue.put(audio_data)
#     return frame

# st.title("Live Video + Whisper Transcription")

# webrtc_ctx = webrtc_streamer(
#     key="speech-to-text",
#     mode=WebRtcMode.SENDRECV,
#     audio_frame_callback=audio_frame_callback,
#     media_stream_constraints={"video": True, "audio": True},
# )

# # Container for transcription text
# transcript_placeholder = st.empty()
# full_transcript = ""

# # Processing Loop
# if webrtc_ctx.state.playing:
#     while True:
#         # Collect ~3 seconds of audio for a stable transcription
#         audio_buffer = []
#         while len(audio_buffer) < 50: # Adjust based on frame rate
#             try:
#                 data = audio_queue.get(timeout=1.0)
#                 audio_buffer.append(data)
#             except queue.Empty:
#                 break
        
#         if audio_buffer:
#             concat_audio = np.concatenate(audio_buffer)
#             # Transcribe the buffer
#             result = model.transcribe(concat_audio, fp16=False)
#             text = result['text'].strip()
            
#             if text:
#                 full_transcript += " " + text
#                 transcript_placeholder.markdown(f"**Live Transcript:** {full_transcript}")



import openai
import streamlit as st
from streamlit_webrtc import webrtc_streamer, WebRtcMode
import whisper
import numpy as np
import queue
import os
import ssl
from dotenv import load_dotenv

# --- SSL Fix for Mac/Windows if needed ---
if not os.environ.get('PYTHONHTTPSVERIFY', '') and getattr(ssl, '_create_unverified_context', None):
    ssl._create_default_https_context = ssl._create_unverified_context

# --- Load Whisper model ---
@st.cache_resource
def load_whisper():
    return whisper.load_model("tiny.en")

model = load_whisper()
audio_queue = queue.Queue()

def audio_frame_callback(frame):
    audio_data = frame.to_ndarray().flatten().astype(np.float32) / 32768.0
    audio_queue.put(audio_data)
    return frame

st.title("Live Whisper Transcription + OpenAI Verification")

webrtc_ctx = webrtc_streamer(
    key="speech-to-text",
    mode=WebRtcMode.SENDRECV,
    audio_frame_callback=audio_frame_callback,
    media_stream_constraints={"video": True, "audio": True},
)

transcript_placeholder = st.empty()
full_transcript = ""


# Load the variables from .env into the system environment
load_dotenv()

# Retrieve the key
openai.api_key = os.getenv("AI_API_KEY")

# --- OpenAI setup ---
# openai.api_key = st.secrets.get("OPENAI_API_KEY") 
# openai.api_key = "sk-FNkll2S7e5JRdhqwT_VjSg"

 # Store securely in Streamlit secrets

def verify_transcription(text):
    """
    Use OpenAI GPT to check or correct the transcription
    """
    try:
        prompt = (
            "You are a helpful assistant. "
            "Verify the following transcription and correct any mistakes if necessary:\n\n"
            f"Transcription: {text}\n\n"
            "Return only the corrected text."
        )
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        corrected_text = response.choices[0].message.content.strip()
        return corrected_text
    except Exception as e:
        st.error(f"OpenAI API error: {e}")
        return text

# --- Processing loop ---
#if webrtc_ctx.state.playing:
#   while True:
#        audio_buffer = []
#        while len(audio_buffer) < 50:
#            try:
#               data = audio_queue.get(timeout=0.5)
#                audio_buffer.append(data)
#            except queue.Empty:
#                break
        
#        if audio_buffer:
#            concat_audio = np.concatenate(audio_buffer)
#            result = model.transcribe(concat_audio, fp16=False)
#            text = result["text"].strip()
#            print("text")
#            if text:
#               # Verify/correct transcription via OpenAI
#                corrected_text = verify_transcription(text)
#                full_transcript += " " + corrected_text
#                transcript_placeholder.markdown(f"**Live Transcript:** {full_transcript}")



# --- Processing loop ---
if webrtc_ctx.state.playing:
    # Use a container so the UI stays organized
    with st.container():
        # Add a stop button to break the infinite loop if needed
        stop_button = st.button("Stop Transcription")
        
        while not stop_button:
            audio_buffer = []
            # Collect enough audio (roughly 2-3 seconds)
            while len(audio_buffer) < 30: 
                try:
                    data = audio_queue.get(timeout=0.1)
                    audio_buffer.append(data)
                except queue.Empty:
                    break
            
            if audio_buffer:
                concat_audio = np.concatenate(audio_buffer)
                
                # Whisper transcription
                result = model.transcribe(concat_audio, fp16=False)
                raw_text = result["text"].strip()
                
                # Debugging: Print to terminal to see if Whisper is working
                if raw_text:
                    print(f"Whisper heard: {raw_text}")
                    
                    # 4. Verify/correct via OpenAI
                    corrected_text = verify_transcription(raw_text)
                    full_transcript += " " + corrected_text
                    
                    # This updates the UI immediately
                    transcript_placeholder.markdown(f"**Live Transcript:** {full_transcript}")
            
            # Small sleep to prevent the CPU from hitting 100%
            import time
            time.sleep(0.1)