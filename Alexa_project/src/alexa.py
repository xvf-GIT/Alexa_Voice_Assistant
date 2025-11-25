import streamlit as st
import torch
from transformers import pipeline, AutoModelForCausalLM, AutoTokenizer
import sounddevice as sd
import numpy as np
import datetime
import wikipedia
import random
import webbrowser
import time

# Page configuration
st.set_page_config(
    page_title="Alexa Voice Assistant",
    page_icon="🎤",
    layout="wide"
)

# Enhanced CSS with vibrant colors and images
st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;600;700&display=swap');
    
    * {
        font-family: 'Poppins', sans-serif;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #f093fb 100%);
        background-attachment: fixed;
    }
    
    .main::before {
        content: "";
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: 
            radial-gradient(circle at 20% 50%, rgba(255,107,107,0.1) 0%, transparent 50%),
            radial-gradient(circle at 80% 80%, rgba(76,175,80,0.1) 0%, transparent 50%),
            radial-gradient(circle at 40% 20%, rgba(33,150,243,0.1) 0%, transparent 50%);
        pointer-events: none;
        z-index: 1;
    }
    
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 18px;
        font-size: 18px;
        border-radius: 15px;
        border: none;
        font-weight: 600;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.4);
        position: relative;
        overflow: hidden;
    }
    
    .stButton>button::before {
        content: "✨";
        position: absolute;
        top: 50%;
        left: -30px;
        transform: translateY(-50%);
        font-size: 24px;
        transition: all 0.4s ease;
    }
    
    .stButton>button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 12px 35px rgba(102, 126, 234, 0.6);
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
    }
    
    .stButton>button:hover::before {
        left: 50%;
        transform: translate(-50%, -50%) scale(1.5);
        opacity: 0;
    }
    
    .chat-user {
        background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
        color: white;
        padding: 20px 25px;
        border-radius: 25px 25px 5px 25px;
        margin: 15px 0;
        box-shadow: 0 8px 20px rgba(79, 172, 254, 0.4);
        animation: slideInRight 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55);
        position: relative;
        overflow: hidden;
    }
    
    .chat-user::before {
        content: "👤";
        position: absolute;
        top: 10px;
        right: 10px;
        font-size: 24px;
        opacity: 0.3;
    }
    
    .chat-assistant {
        background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        color: #1a1a2e;
        padding: 20px 25px;
        border-radius: 25px 25px 25px 5px;
        margin: 15px 0;
        box-shadow: 0 8px 20px rgba(67, 233, 123, 0.4);
        animation: slideInLeft 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55);
        position: relative;
        overflow: hidden;
        font-weight: 500;
    }
    
    .chat-assistant::before {
        content: "🤖";
        position: absolute;
        top: 10px;
        left: 10px;
        font-size: 24px;
        opacity: 0.3;
    }
    
    @keyframes slideInRight {
        from { 
            opacity: 0; 
            transform: translateX(100px) rotate(5deg); 
        }
        to { 
            opacity: 1; 
            transform: translateX(0) rotate(0deg); 
        }
    }
    
    @keyframes slideInLeft {
        from { 
            opacity: 0; 
            transform: translateX(-100px) rotate(-5deg); 
        }
        to { 
            opacity: 1; 
            transform: translateX(0) rotate(0deg); 
        }
    }
    
    .status-listening {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        color: white;
        padding: 30px;
        border-radius: 20px;
        text-align: center;
        animation: pulse 1.5s ease-in-out infinite;
        box-shadow: 0 10px 30px rgba(255, 107, 107, 0.5);
        border: 3px solid rgba(255, 255, 255, 0.3);
    }
    
    .status-listening::before {
        content: "🎙️";
        display: block;
        font-size: 48px;
        margin-bottom: 10px;
        animation: bounce 1s ease infinite;
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    .status-ready {
        background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
        color: #1a1a2e;
        padding: 30px;
        border-radius: 20px;
        text-align: center;
        box-shadow: 0 10px 30px rgba(67, 233, 123, 0.5);
        border: 3px solid rgba(255, 255, 255, 0.5);
    }
    
    .status-ready::before {
        content: "✅";
        display: block;
        font-size: 48px;
        margin-bottom: 10px;
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    .stTextInput>div>div>input {
        background: rgba(255, 255, 255, 0.1);
        color: white;
        border: 2px solid rgba(255, 255, 255, 0.3);
        border-radius: 15px;
        padding: 15px;
        font-size: 16px;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .stTextInput>div>div>input:focus {
        border-color: #667eea;
        box-shadow: 0 0 20px rgba(102, 126, 234, 0.5);
        background: rgba(255, 255, 255, 0.15);
    }
    
    h1, h2, h3, p, li {
        color: white !important;
    }
    
    h1 {
        font-size: 3em !important;
        font-weight: 700 !important;
        text-shadow: 0 5px 15px rgba(0,0,0,0.3);
        margin-bottom: 10px !important;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        padding: 25px;
        border-radius: 20px;
        text-align: center;
        color: white;
        margin: 15px 0;
        box-shadow: 0 10px 30px rgba(240, 147, 251, 0.4);
        border: 2px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 40px rgba(240, 147, 251, 0.6);
    }
    
    .metric-card::before {
        content: "📊";
        display: block;
        font-size: 40px;
        margin-bottom: 10px;
    }
    
    .welcome-banner {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.3) 0%, rgba(118, 75, 162, 0.3) 100%);
        border: 2px solid rgba(255, 255, 255, 0.3);
        border-radius: 20px;
        padding: 30px;
        text-align: center;
        backdrop-filter: blur(10px);
        margin: 20px 0;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
    }
    
    .welcome-banner::before {
        content: "👋";
        display: block;
        font-size: 60px;
        margin-bottom: 15px;
        animation: wave 1.5s ease-in-out infinite;
    }
    
    @keyframes wave {
        0%, 100% { transform: rotate(0deg); }
        25% { transform: rotate(20deg); }
        75% { transform: rotate(-20deg); }
    }
    
    .command-card {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.1) 0%, rgba(255, 255, 255, 0.05) 100%);
        border: 2px solid rgba(255, 255, 255, 0.2);
        border-radius: 15px;
        padding: 15px;
        margin: 10px 0;
        backdrop-filter: blur(10px);
        transition: all 0.3s ease;
    }
    
    .command-card:hover {
        background: linear-gradient(135deg, rgba(255, 255, 255, 0.2) 0%, rgba(255, 255, 255, 0.1) 100%);
        transform: translateX(5px);
        border-color: #667eea;
    }
    
    .sidebar .stButton>button {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        margin: 10px 0;
    }
    
    .chat-container {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 20px;
        padding: 20px;
        backdrop-filter: blur(10px);
        border: 2px solid rgba(255, 255, 255, 0.1);
        min-height: 400px;
        max-height: 600px;
        overflow-y: auto;
    }
    
    /* Scrollbar styling */
    .chat-container::-webkit-scrollbar {
        width: 10px;
    }
    
    .chat-container::-webkit-scrollbar-track {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 10px;
    }
    
    .chat-container::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
    }
    
    .footer-gradient {
        background: linear-gradient(135deg, rgba(102, 126, 234, 0.2) 0%, rgba(118, 75, 162, 0.2) 100%);
        border-radius: 15px;
        padding: 20px;
        margin-top: 20px;
        border: 2px solid rgba(255, 255, 255, 0.2);
        backdrop-filter: blur(10px);
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'chat_history_ids' not in st.session_state:
    st.session_state.chat_history_ids = None
if 'models_loaded' not in st.session_state:
    st.session_state.models_loaded = False
if 'is_listening' not in st.session_state:
    st.session_state.is_listening = False

# Load models function
@st.cache_resource
def load_models():
    try:
        stt = pipeline("automatic-speech-recognition", model="openai/whisper-base")
        tokenizer = AutoTokenizer.from_pretrained("microsoft/DialoGPT-medium")
        model = AutoModelForCausalLM.from_pretrained("microsoft/DialoGPT-medium")
        return stt, tokenizer, model, None
    except Exception as e:
        return None, None, None, str(e)

# Record audio
def record_audio(duration=5, fs=16000):
    try:
        audio = sd.rec(int(duration * fs), samplerate=fs, channels=1, dtype='float32')
        sd.wait()
        return np.squeeze(audio), None
    except Exception as e:
        return None, str(e)

# Generate AI response
def generate_response(user_input, tokenizer, model):
    try:
        new_input_ids = tokenizer.encode(user_input + tokenizer.eos_token, return_tensors="pt")
        
        if st.session_state.chat_history_ids is not None:
            input_ids = torch.cat([st.session_state.chat_history_ids, new_input_ids], dim=-1)
        else:
            input_ids = new_input_ids
        
        response_ids = model.generate(
            input_ids,
            max_new_tokens=80,
            pad_token_id=tokenizer.eos_token_id,
            do_sample=True,
            top_p=0.9,
            temperature=0.7
        )
        
        st.session_state.chat_history_ids = response_ids
        response = tokenizer.decode(response_ids[:, input_ids.shape[-1]:][0], skip_special_tokens=True)
        return response
    except Exception as e:
        return f"Error generating response: {str(e)}"

# Handle commands
def handle_command(command, tokenizer, model):
    cmd = command.lower()
    
    if "time" in cmd:
        now = datetime.datetime.now().strftime("%I:%M %p")
        return f"⏰ The time is {now}."
    
    elif any(word in cmd for word in ["date", "day is it", "today's date"]):
        today = datetime.datetime.now().strftime("%A, %B %d, %Y")
        return f"📅 Today is {today}."
    
    elif "how are you" in cmd:
        responses = [
            "I'm doing great! Thanks for asking! 😊",
            "Feeling awesome today! How about you? ✨",
            "I'm always happy to talk with you! 🎉",
            "Running at full power! Ready to help! 💪"
        ]
        return random.choice(responses)
    
    elif "who is" in cmd or "what is" in cmd:
        person = cmd.replace("who is", "").replace("what is", "").strip()
        if person:
            try:
                info = wikipedia.summary(person, sentences=2)
                return f"📚 {info}"
            except:
                return "❌ Sorry, I couldn't find information on that."
        else:
            return "❓ Please tell me what you want to know."
    
    elif "google" in cmd and any(x in cmd for x in ["open", "go to", "launch"]):
        try:
            webbrowser.open("https://www.google.com")
            return "🌐 Opening Google in your browser."
        except:
            return "⚠️ Cannot open browser from this environment."
    
    elif "youtube" in cmd:
        query = cmd.replace("play", "").replace("on youtube", "").replace("youtube", "").strip()
        try:
            if query:
                webbrowser.open(f"https://www.youtube.com/results?search_query={query}")
                return f"▶️ Opening YouTube search for '{query}'."
            else:
                webbrowser.open("https://www.youtube.com")
                return "▶️ Opening YouTube in your browser."
        except:
            return "⚠️ Cannot open browser from this environment."
    
    elif "search" in cmd or "google search" in cmd:
        query = cmd.replace("search", "").replace("google", "").strip()
        if query:
            try:
                webbrowser.open(f"https://www.google.com/search?q={query}")
                return f"🔍 Searching Google for '{query}'."
            except:
                return "⚠️ Cannot open browser from this environment."
        else:
            return "❓ What do you want me to search for?"
    
    elif "thank" in cmd:
        return "You're welcome! Happy to help! 😊"
    
    elif any(word in cmd for word in ["bye", "goodbye", "see you"]):
        return "Goodbye! Have a great day! 👋"
    
    else:
        return generate_response(command, tokenizer, model)

# Main UI
st.title("🎤 Alexa Voice Assistant")
st.markdown("### 🌟 AI-Powered Virtual Assistant with Style")

# Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    
    # Recording duration
    duration = st.slider("🎚️ Recording Duration (seconds)", 3, 10, 5)
    
    # Statistics with enhanced styling
    st.subheader("📊 Statistics")
    st.markdown(f"""
    <div class="metric-card">
        <h1 style="margin: 0; font-size: 3em;">{len(st.session_state.chat_history)}</h1>
        <p style="margin: 5px 0 0 0; font-size: 1.2em;">Total Messages</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Clear history button
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.chat_history_ids = None
        st.success("✅ History cleared!")
        time.sleep(1)
        st.rerun()
    
    st.markdown("---")
    
    # Commands list with cards
    st.markdown("### 📋 Available Commands")
    
    st.markdown("""
    <div class="command-card">
        <strong>⏰ Time & Date</strong><br>
        "What time is it?"<br>
        "What's the date?"
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="command-card">
        <strong>📚 Information</strong><br>
        "Who is [person]?"<br>
        "What is [topic]?"
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="command-card">
        <strong>🔍 Web Actions</strong><br>
        "Search for [query]"<br>
        "Open Google"<br>
        "Play [video] on YouTube"
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="command-card">
        <strong>💬 Conversation</strong><br>
        Ask anything!<br>
        General chat
    </div>
    """, unsafe_allow_html=True)

# Load models
if not st.session_state.models_loaded:
    with st.spinner("🤖 Loading AI models... This may take a minute..."):
        stt_pipeline, tokenizer, model, error = load_models()
        if error:
            st.error(f"❌ Error loading models: {error}")
            st.info("💡 Make sure you have internet connection and enough disk space.")
            st.stop()
        else:
            st.session_state.models_loaded = True
            st.success("✅ Models loaded successfully!")
            time.sleep(1)
else:
    stt_pipeline, tokenizer, model, _ = load_models()

# Main content area
col_main, col_status = st.columns([3, 1])

with col_status:
    st.markdown("### 🎯 Status")
    if st.session_state.is_listening:
        st.markdown("""
        <div class="status-listening">
            <h2 style="margin: 0;">LISTENING</h2>
            <p style="margin: 5px 0 0 0;">Speak now...</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="status-ready">
            <h2 style="margin: 0; color: #1a1a2e;">READY</h2>
            <p style="margin: 5px 0 0 0; color: #1a1a2e;">Click to start</p>
        </div>
        """, unsafe_allow_html=True)

with col_main:
    # Display chat history
    st.subheader("💬 Conversation")
    
    if len(st.session_state.chat_history) == 0:
        st.markdown("""
        <div class="welcome-banner">
            <h2 style="margin: 10px 0;">Welcome to Alexa Voice Assistant!</h2>
            <p style="font-size: 1.1em; margin: 10px 0;">Start by recording a voice command or typing a message below.</p>
            <p style="font-size: 0.9em; opacity: 0.8;">Try saying "What time is it?" or "Tell me about Python"</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown('<div class="chat-container">', unsafe_allow_html=True)
        for chat in st.session_state.chat_history:
            if chat['role'] == 'user':
                st.markdown(f'<div class="chat-user"><strong>You:</strong> {chat["content"]}</div>', unsafe_allow_html=True)
            else:
                st.markdown(f'<div class="chat-assistant"><strong>Alexa:</strong> {chat["content"]}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

# Input section
st.markdown("---")
col1, col2 = st.columns(2)

with col1:
    if st.button("🎤 Record Voice Command", use_container_width=True, type="primary"):
        st.session_state.is_listening = True
        
        # Show recording status
        status_placeholder = st.empty()
        status_placeholder.info(f"🎧 Recording for {duration} seconds... Speak now!")
        
        audio, error = record_audio(duration=duration)
        st.session_state.is_listening = False
        status_placeholder.empty()
        
        if error:
            st.error(f"❌ Recording error: {error}")
        elif audio is not None:
            with st.spinner("🧠 Processing your speech..."):
                try:
                    result = stt_pipeline(audio)
                    transcription = result.get("text", "").strip()
                    
                    if transcription:
                        # Add user message
                        st.session_state.chat_history.append({
                            'role': 'user',
                            'content': transcription
                        })
                        
                        # Generate response
                        with st.spinner("💭 Thinking..."):
                            response = handle_command(transcription, tokenizer, model)
                        
                        # Add assistant response
                        st.session_state.chat_history.append({
                            'role': 'assistant',
                            'content': response
                        })
                        
                        st.success("✅ Command processed successfully!")
                        time.sleep(0.5)
                        st.rerun()
                    else:
                        st.warning("⚠️ No speech detected. Please try again.")
                except Exception as e:
                    st.error(f"❌ Error processing speech: {str(e)}")

with col2:
    st.markdown("#### ⌨️ Or type your message:")
    with st.form("text_input_form", clear_on_submit=True):
        text_input = st.text_input("Type here...", label_visibility="collapsed", placeholder="Type your message...")
        submit = st.form_submit_button("📤 Send", use_container_width=True, type="primary")
        
        if submit and text_input:
            # Add user message
            st.session_state.chat_history.append({
                'role': 'user',
                'content': text_input
            })
            
            # Generate response
            with st.spinner("💭 Thinking..."):
                response = handle_command(text_input, tokenizer, model)
            
            # Add assistant response
            st.session_state.chat_history.append({
                'role': 'assistant',
                'content': response
            })
            
            st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div class="footer-gradient" style="text-align: center;">
    <h3 style="margin: 0 0 10px 0;">🤖 Powered by Advanced AI</h3>
    <p style="font-size: 1em; margin: 5px 0;"><strong>OpenAI Whisper</strong> (Speech Recognition) • <strong>Microsoft DialoGPT</strong> (Conversational AI)</p>
    <p style="font-size: 0.9em; opacity: 0.8; margin: 10px 0 0 0;">💻 Built with Streamlit | 🎨 Colorful Professional Theme</p>
</div>
""", unsafe_allow_html=True)