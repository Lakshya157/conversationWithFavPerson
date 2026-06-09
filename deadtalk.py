import streamlit as st
import google.generativeai as genai
import os
import tempfile
from datetime import datetime
from gtts import gTTS
import base64

# Page Config
st.set_page_config(
    page_title="Dead Man's Bot",
    page_icon="👻",
    layout="wide"
)

# CSS for dark theme and emotional design
st.markdown("""
<style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    .memory-box {
        border-left: 4px solid #ff4b4b;
        padding: 1rem;
        margin: 1rem 0;
        background: #1e1e1e;
    }
    .voice-message {
        background: #2a2a2a;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar for API and Data Upload
with st.sidebar:
    st.title("⚙️ Configuration")
    api_key = st.text_input("Enter Gemini API Key", type="password")
    
    if not api_key:
        st.warning("Please enter your Gemini API key")
        st.stop()
    
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-2.0-flash')
        st.success("API Connected!")
    except Exception as e:
        st.error(f"API Error: {str(e)}")
        st.stop()
    
    st.divider()
    st.subheader("📤 Upload Memories")
    
    # Data Upload Sections
    whatsapp_chat = st.file_uploader("WhatsApp Chat Export (.txt)", type=['txt'])
    voice_memo = st.file_uploader("Voice Memos (.mp3/.wav)", type=['mp3', 'wav'])
    text_notes = st.file_uploader("Text Notes/Emails (.txt/.pdf)", type=['txt', 'pdf'])
    social_data = st.file_uploader("Social Media Archive (.json)", type=['json'])
    
    st.divider()
    st.caption("""
    **Ethical Note:**  
    This tool requires explicit consent from the person being memorialized or their legal heirs.
    """)

# Main App
st.title("👻 Dead Man's Bot")
st.subheader("Keep their memories alive through AI")

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "I'm here to help you connect with their memories. What would you like to ask?"}
    ]

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        
        # Show voice button for assistant messages
        if message["role"] == "assistant" and "audio" not in message:
            tts = gTTS(text=message["content"], lang='en', slow=False)
            with tempfile.NamedTemporaryFile(delete=False) as fp:
                tts.save(f"{fp.name}.mp3")
                audio_file = open(f"{fp.name}.mp3", "rb")
                audio_bytes = audio_file.read()
                st.audio(audio_bytes, format='audio/mp3')
                message["audio"] = audio_bytes

# User input
if prompt := st.chat_input("Example: What advice would you give about..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Consulting their memories..."):
            try:
                # Construct context from uploaded files
                context = "Respond as if you are the deceased person, using their typical language patterns. "
                
                if whatsapp_chat:
                    context += f"\n\nWhatsApp chat history:\n{whatsapp_chat.getvalue().decode('utf-8')[:5000]}"
                
                if text_notes:
                    context += f"\n\nPersonal notes:\n{text_notes.getvalue().decode('utf-8')[:5000]}"
                
                full_prompt = f"""
                {context}
                
                The living person asks: {prompt}
                
                Respond in first person as if you're the deceased, using:
                - Their typical speaking style
                - Known memories
                - Emotional tone
                - Life philosophy
                
                If unsure, respond with comforting wisdom in their voice.
                """
                
                response = model.generate_content(full_prompt)
                
                # Display response
                st.markdown(response.text)
                
                # Generate and display voice
                tts = gTTS(text=response.text, lang='en', slow=False)
                with tempfile.NamedTemporaryFile(delete=False) as fp:
                    tts.save(f"{fp.name}.mp3")
                    audio_file = open(f"{fp.name}.mp3", "rb")
                    audio_bytes = audio_file.read()
                    st.audio(audio_bytes, format='audio/mp3')
                
                # Store in history
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": response.text,
                    "audio": audio_bytes
                })
                
            except Exception as e:
                st.error(f"Error generating response: {str(e)}")
                st.session_state.messages.append({
                    "role": "assistant", 
                    "content": "I'm having trouble accessing those memories right now. Could you ask differently?"
                })

# Memory Visualization Section
st.divider()
st.subheader("🕯️ Memory Lane")

if "messages" in st.session_state and len(st.session_state.messages) > 1:
    cols = st.columns(3)
    with cols[0]:
        st.markdown("""
        <div class="memory-box">
            <h4>Recent Conversation</h4>
            <p>Their digital presence continues through your questions</p>
        </div>
        """, unsafe_allow_html=True)
    
    with cols[1]:
        st.markdown("""
        <div class="memory-box">
            <h4>Wisdom Preserved</h4>
            <p>{count} lessons captured</p>
        </div>
        """.format(count=len(st.session_state.messages)//2), unsafe_allow_html=True)
    
    with cols[2]:
        st.markdown("""
        <div class="memory-box">
            <h4>Emotional Legacy</h4>
            <p>Last interaction: {date}</p>
        </div>
        """.format(date=datetime.now().strftime("%d %b %Y")), unsafe_allow_html=True)

# Ethical Footer
st.divider()
st.caption("""
**Ethical Considerations:**  
This tool is designed for bereavement support only. All data remains private and is not stored permanently. 
Consult mental health professionals if experiencing prolonged grief.
""")