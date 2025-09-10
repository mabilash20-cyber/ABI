
import asyncio
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from http.client import HTTPException
import logging
import os
import smtplib
from typing import Optional
import requests
from langchain_community.tools import DuckDuckGoSearchRun
from livekit.agents import function_tool, RunContext
import subprocess
import webbrowser
from langchain_community.chat_models import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv
from fastapi.responses import FileResponse
from fastapi import HTTPException
import asyncio
import pytesseract
from PIL import Image as PILImage 
from ultralytics import YOLO
from typing import List

@function_tool()
async def media_info_fetcher(context: RunContext) -> str:
    try:
        title = getattr(context, "text", None) or "Interstellar"
        logging.info(f"Fetching media info for: {title}")
        # Simulate API call to TMDb or Jikan
        return f"Metadata fetched for '{title}': Poster, Trailer, Streaming links"
    except Exception as e:
        logging.error(f"Error fetching media info: {e}")
        raise HTTPException(500, detail="Media info fetch failed.") 
    
@function_tool()
async def music_recognition_tool(context: RunContext) -> str:
    try:
        song_query = getattr(context, "text", None) or "Blinding Lights"
        logging.info(f"Recognizing music for: {song_query}")
        
        # Simulate music recognition API call (e.g., ACRCloud, Shazam, etc.)
        # In a real implementation, you'd pass an audio fingerprint or title
        return (
            f"Music recognized: '{song_query}'\n"
            f"Artist: The Weeknd\n"
            f"Album: After Hours\n"
            f"Release Year: 2020\n"
            f"Streaming Links: Spotify, Apple Music, YouTube"
        )
    except Exception as e:
        logging.error(f"Error recognizing music: {e}")
        raise HTTPException(500, detail="Music recognition failed.")
    

@function_tool()
async def detect_objects(context: RunContext, image_path: str) -> List[str]:
    """
    Detect objects in an image using YOLOv8.
    """
    try:
        # Load pretrained YOLOv8 model (you can specify 'yolov8n', 'yolov8s', etc.)
        model = YOLO("yolov8n.pt")  # Replace with your preferred model variant

        # Run inference
        results = model(image_path)

        # Extract detected object names
        detected_objects = []
        for result in results:
            for box in result.boxes:
                cls_id = int(box.cls)
                label = model.names[cls_id]
                detected_objects.append(label)

        logging.info(f"Detected objects in {image_path}: {detected_objects}")
        return detected_objects

    except Exception as e:
        logging.error(f"Error detecting objects in {image_path}: {e}")
        return [f"Error occurred while processing {image_path}."]


@function_tool()
async def google_lens_tool(context: RunContext) -> str:
    try:
        # Extract image path from context
        image_path = getattr(context, "file_path", None)

        if not image_path or not os.path.exists(image_path):
            logging.warning("Google Lens tool: No valid image path provided.")
            raise ValueError("No valid image provided.")

        logging.info(f"Google Lens tool analyzing image: {image_path}")

        # Load and process image
        img = PILImage.open(image_path)
        text = pytesseract.image_to_string(img)

        # Simulated object detection (placeholder)
        detected_objects = ["text", "shapes", "colors"]  # You can replace this with real detection logic

        result = (
            f"🧠 Google Lens Analysis\n\n"
            f"📄 Detected Text:\n{text.strip() or 'No readable text found.'}\n\n"
            f"🔍 Detected Objects: {', '.join(detected_objects)}"
        )
        return result

    except Exception as e:
        logging.error(f"Google Lens tool failed: {e}")
        raise HTTPException(status_code=500, detail="Image analysis failed.")
    

@function_tool()
async def image_generator(context: RunContext) -> str:
    try:
        prompt = getattr(context, "text", None) or "A futuristic cityscape at sunset"
        logging.info(f"Image generation prompt: {prompt}")
        # Simulate image generation
        return f"Image generated for prompt: '{prompt}' (URL or base64 here)"
    except Exception as e:
        logging.error(f"Error generating image: {e}")
        raise HTTPException(500, detail="Image generation failed.")
    
@function_tool()
async def speech_to_text(
    context: RunContext  # type: ignore
) -> str:
    """
    Convert spoken audio to text using a speech recognition engine.
    """
    try:
        # Safely extract input from context
        audio_data = getattr(context, "audio", None) or getattr(context, "data", None)

        if not audio_data:
            logging.warning("No audio input found in context.")
            return "No audio input provided."

        logging.info(f"Speech-to-text triggered for audio: {audio_data}")

        # Simulated transcription (replace with actual STT logic)
        transcribed_text = "This is a sample transcription of the audio input."
        return f"Transcribed text: '{transcribed_text}'"
    except Exception as e:
        logging.error(f"Error in speech-to-text: {e}")
        return "An error occurred while converting speech to text."
    

@function_tool()
async def video_generator(context: RunContext) -> FileResponse:
    """
    Generate a video based on a descriptive prompt and return it as a downloadable file.
    """
    try:
        prompt = context.input or "A futuristic drone flyover"
        logging.info(f"Video generation prompt: {prompt}")

        filename = f"{prompt.replace(' ', '_')}.mp4"
        filepath = os.path.join("generated", filename)

        # Simulated video creation
        with open(filepath, "wb") as f:
            f.write(b"FAKE_VIDEO_DATA")  # Replace with actual video bytes

        return FileResponse(
            path=filepath,
            media_type="video/mp4",
            filename=filename
        )

    except Exception as e:
        logging.error(f"Error generating video: {e}")
        raise HTTPException(status_code=500, detail="Video generation failed.")

def generate_image(prompt):
    api_key = os.getenv("IMAGE_API_KEY")
    response = requests.post("https://api.example.com/generate-image", json={"prompt": prompt}, headers={"Authorization": f"Bearer {api_key}"})
    return response.json().get("url", "Image generation failed.")

def generate_video(prompt):
    # Placeholder for video generation logic
    return "Video generation is under development."

    

@function_tool()
async def text_to_speech(
    context: RunContext  # type: ignore
) -> str:
    """
    Convert text to spoken audio using a TTS engine.
    """
    try:
        # Simulate TTS (replace with actual audio generation)
        text = context.input or "Hello, this is a sample voice response."
        logging.info(f"Text-to-speech triggered for: {text}")
        return f"Playing synthesized voice for: '{text}'"
    except Exception as e:
        logging.error(f"Error in text-to-speech: {e}")
        return "An error occurred while converting text to speech."
    

@function_tool()
async def get_weather(
        context: RunContext, # type: ignore
        city:str) -> str:
        """
        Get the current weather for a given city.
        """
        try:
            response = requests.get(
                f"https://wttr.in/{city}?format=3")
            if response.status_code == 200:
                logging.info(f"Weather for {city}: {response.text.strip()}")
                return response.text.strip()
            else:
                logging.error(f"Failed to get weather for {city}: {response.status_code}")
                return f"could not retrieve weather for {city}."
        except Exception as e:
            logging.error(f"Error retrieving weather for{city}: {e}")
            return f"An error occured while retrieving weather for {city}."


@function_tool()
async def access_android_settings(
    context: RunContext,  # type: ignore
    setting_type: str
) -> str:
    """
    Access Android phone settings using subprocess and the 'am' command.
    Requires shell access on Android (e.g., via Termux).
    """
    try:
        # Mapping of setting types to Android intents
        settings_intents = {
            "wifi": "android.settings.WIFI_SETTINGS",
            "bluetooth": "android.settings.BLUETOOTH_SETTINGS",
            "location": "android.settings.LOCATION_SOURCE_SETTINGS",
            "display": "android.settings.DISPLAY_SETTINGS",
            "security": "android.settings.SECURITY_SETTINGS"
        }

        intent = settings_intents.get(setting_type.lower())
        if intent:
            # Launch the settings activity using shell command
            subprocess.run(["am", "start", "-a", intent], check=True)
            logging.info(f"Opened {setting_type} settings via subprocess.")
            return f"Opening {setting_type} settings on your Android device."
        else:
            return f"Setting type '{setting_type}' is not supported."

    except subprocess.CalledProcessError as e:
        logging.error(f"Subprocess error: {e}")
        return "Failed to launch settings. Make sure your device allows shell commands."
    except Exception as e:
        logging.error(f"General error: {e}")
        return "An error occurred while trying to access Android settings."
    

@function_tool()
async def get_calendar(
    context: RunContext,  # type: ignore
    city: str
) -> str:
    """
    Get the current calendar date and weekday for a given city using WorldTimeAPI.
    """
    try:
        # Normalize city input
        city_formatted = city.lower().replace(" ", "_")
        url = f"https://worldtimeapi.org/api/timezone/Asia/{city_formatted}"
        response = requests.get(url)

        if response.status_code == 200:
            data = response.json()
            datetime_str = data.get("datetime", "")
            date_only = datetime_str.split("T")[0]  # YYYY-MM-DD
            weekday = data.get("day_of_week", None)

            # Map weekday number to name
            weekday_names = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
            weekday_name = weekday_names[int(weekday)] if weekday is not None else "Unknown"

            logging.info(f"Date in {city}: {date_only} ({weekday_name})")
            return f"Today in {city} is {weekday_name}, {date_only}"
        else:
            logging.error(f"Failed to get calendar date for {city}: {response.status_code}")
            return f"Could not retrieve calendar date for {city}."
    except Exception as e:
        logging.error(f"Error retrieving calendar date for {city}: {e}")
        return f"An error occurred while retrieving calendar date for {city}."
    
        
@function_tool()
async def get_time(
    context: RunContext,  # type: ignore
    city: str
) -> str:
    """
    Get the current time for a given city using WorldTimeAPI.
    """
    try:
        # Normalize city input to lowercase and replace spaces with underscores
        city_formatted = city.lower().replace(" ", "_")
        response = requests.get(f"https://worldtimeapi.org/api/timezone/Asia/{city_formatted}")

        if response.status_code == 200:
            data = response.json()
            datetime_str = data.get("datetime", "")
            time_only = datetime_str.split("T")[1].split(".")[0]  # Extract HH:MM:SS
            logging.info(f"Time in {city}: {time_only}")
            return f"The current time in {city} is {time_only}"
        else:
            logging.error(f"Failed to get time for {city}: {response.status_code}")
            return f"Could not retrieve time for {city}."
    except Exception as e:
        logging.error(f"Error retrieving time for {city}: {e}")
        return f"An error occurred while retrieving time for {city}."
    
@function_tool()
async def alexa_assistant(
    context: RunContext,  # type: ignore
    category: str,
    command: str,
    target: str = ""
) -> str:
    """
    Simulates Alexa-style smart assistant functionality across categories:
    smart_home, family, kids, wellness, security, kitchen, productivity, info.
    """
    try:
        category = category.lower()

        if category == "smart_home":
            if command == "turn_on":
                return f"Turning on the {target} now."
            elif command == "set_temperature":
                return f"Setting the thermostat to {target} degrees."
            elif command == "lock":
                return f"Locking the {target}."

        elif category == "family":
            if command == "announce":
                return f"Announcing to all devices: '{target}'"
            elif command == "call":
                return f"Calling {target} now."

        elif category == "kids":
            if command == "story":
                return f"Starting a bedtime story for {target}."
            elif command == "game":
                return f"Launching a fun game for {target}."

        elif category == "wellness":
            if command == "meditate":
                return f"Starting a 5-minute guided meditation."
            elif command == "affirmation":
                return f"Here's an affirmation: '{target}'"

        elif category == "security":
            if command == "monitor":
                return f"Activating home monitoring mode."
            elif command == "alert":
                return f"Sending a security alert: '{target}'"

        elif category == "kitchen":
            if command == "timer":
                return f"Setting a kitchen timer for {target} minutes."
            elif command == "convert":
                return f"Converting {target} for your recipe."

        elif category == "productivity":
            if command == "reminder":
                return f"Reminder set: '{target}'"
            elif command == "todo":
                return f"Added to your to-do list: '{target}'"

        elif category == "info":
            if command == "weather":
                return f"Fetching current weather for {target}."
            elif command == "news":
                return f"Here’s the latest news: '{target}'"

        else:
            return f"Sorry, I don't recognize the category '{category}'."

    except Exception as e:
        logging.error(f"Alexa-style assistant error: {e}")
        return "Something went wrong while processing your request."


@function_tool()
async def search_web(
    context: RunContext,  # type: ignore
    query: str
) -> str:
    """
    Search the web using DuckDuckGoSearchRun.
    """
    try:
        loop = asyncio.get_event_loop()
        results = await loop.run_in_executor(None, lambda: DuckDuckGoSearchRun().run(tool_input=query))
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."


    
@function_tool()
async def track_friend_location(
    context: RunContext,  # type: ignore
    contact_name: str,
    contact_number: str
) -> str:
    """
    Track the location of a friend using their contact name and number.
    Simulates a database lookup. Requires prior consent and regular location updates.
    """
    try:
        # Simulated database of location data
        location_db = {
            "9876543210": {
                "name": "Arun",
                "latitude": 13.0827,
                "longitude": 80.2707,
                "address": "Chennai, Tamil Nadu, India"
            },
            "9123456789": {
                "name": "Priya",
                "latitude": 12.9716,
                "longitude": 77.5946,
                "address": "Bangalore, Karnataka, India"
            }
        }

        # Lookup by contact number
        location_data = location_db.get(contact_number)

        if location_data and location_data["name"].lower() == contact_name.lower():
            logging.info(f"Location for {contact_name} ({contact_number}): {location_data}")
            return (
                f"{contact_name} is currently at {location_data['address']} "
                f"(Lat: {location_data['latitude']}, Long: {location_data['longitude']})"
            )
        else:
            return f"No location data found for {contact_name} with number {contact_number}."

    except Exception as e:
        logging.error(f"Error tracking location for {contact_name} ({contact_number}): {e}")
        return f"Could not retrieve location for {contact_name}. Please check the input or try again later."



@function_tool()
async def navigate_with_maps(
    context: RunContext,  # type: ignore
    destination: str
) -> str:
    """
    Provide navigation directions and traffic information using a mapping service.
    """
    try:
        # Simulate fetching navigation and traffic data
        directions = f"Fetching directions and traffic info to '{destination}'..."
        logging.info(f"Navigation request for '{destination}': {directions}")
        return directions
    except Exception as e:
        logging.error(f"Error retrieving navigation info for '{destination}': {e}")
        return f"An error occurred while retrieving navigation info for '{destination}'."
    

@function_tool()
async def track_location(
    context: RunContext  # type: ignore
) -> str:
    """
    Track and return the user's current location using a location service.
    """
    try:
        # Simulate location tracking
        location = "Tracking your current location... (e.g., Madhavaram, TN, India)"
        logging.info(f"User location tracked: {location}")
        return location
    except Exception as e:
        logging.error(f"Error tracking location: {e}")
        return "An error occurred while tracking your location."
    
@function_tool()
async def play_media(
    context: RunContext,  # type: ignore
    media_type: str,
    title: str
) -> str:
    """
    Simulate playing a song, video, or movie based on the media type and title.
    """
    try:
        # Simulate media playback
        playback_message = f"🎶 Playing {media_type}: '{title}'... Enjoy!"
        logging.info(f"Media playback initiated: {playback_message}")
        return playback_message
    except Exception as e:
        logging.error(f"Error playing {media_type} '{title}': {e}")
        return f"An error occurred while trying to play '{title}'."
    
    
@function_tool()
async def request_device_access(
    context: RunContext,  # type: ignore
    device_id: str,
    permission_type: str
) -> str:
    """
    Simulate requesting access to a nearby Android device for specific information or control.
    """
    try:
        # Simulate permission request
        response = (
            f"Requesting '{permission_type}' access from device '{device_id}'... 🔐\n"
            "Waiting for user authorization."
        )
        logging.info(f"Access request sent to device '{device_id}' for '{permission_type}'")
        return response
    except Exception as e:
        logging.error(f"Error requesting access to device '{device_id}': {e}")
        return f"An error occurred while requesting access to '{device_id}'."


from dotenv import load_dotenv
load_dotenv()

@function_tool()
async def language_assistant(
    context: RunContext,  # type: ignore
    task: str,
    text: str,
    target_language: str = "",
    tone: str = "neutral"
) -> str:
    """
    Multi-language assistant that can translate, detect language, and adapt tone.
    Supported tasks: translate, detect, greet, rephrase.
    """
    try:
        model = ChatOpenAI(model="gpt-4o-mini")

        if task == "translate":
            messages = [
                SystemMessage(content="You are a translator. Translate the given text into the specified language. Respond with only the translation."),
                HumanMessage(content=f"Translate '{text}' into {target_language}")
            ]

        elif task == "detect":
            messages = [
                SystemMessage(content="You are a language expert. Detect the language of the given text and respond with only the language name."),
                HumanMessage(content=f"Detect the language of: '{text}'")
            ]

        elif task == "greet":
            messages = [
                SystemMessage(content="You are a cultural assistant. Provide a culturally appropriate greeting in the specified language."),
                HumanMessage(content=f"Greet someone in {target_language}")
            ]

        elif task == "rephrase":
            messages = [
                SystemMessage(content="You are a multilingual rephraser. Rephrase the given text in the specified language and tone."),
                HumanMessage(content=f"Rephrase '{text}' in {target_language} with a {tone} tone.")
            ]

        else:
            return f"Unsupported task: '{task}'. Please use translate, detect, greet, or rephrase."

        response = model.invoke(messages).content
        logging.info(f"{task.capitalize()} result: {response}")
        return response

    except Exception as e:
        logging.error(f"{task.capitalize()} task failed: {e}")
        return f"An error occurred while performing '{task}' in {target_language}."


@function_tool()
async def launch_app(package_name: str) -> str:
    """Launch a desktop app by its executable name or path."""
    try:
        subprocess.Popen([package_name])
        return f"Launched {package_name}"
    except FileNotFoundError:
        return f"App '{package_name}' not found or not installed."
    except Exception as e:
        return f"Error launching app: {str(e)}"

@function_tool()
async def make_call(phone_number: str,name: str) -> str:
    """Simulate a phone call by opening a tel: URI (desktop only)."""
    try:
        webbrowser.open(f"tel:{phone_number},tel:{name}")
        return f"Attempted to initiate call to {phone_number},{name}"
    except Exception as e:
        return f"Error making call: {str(e)}"

@function_tool()
async def send_whatsapp_message(phone_number: str, message: str) -> str:
    """Send a WhatsApp message via browser link."""
    try:
        url = f"https://wa.me/{phone_number}?text={message}"
        webbrowser.open(url)
        return f"Opened WhatsApp chat with {phone_number}"
    except Exception as e:
        return f"Error sending WhatsApp message: {str(e)}"
    

@function_tool()    
async def send_email(
    context: RunContext,  # type: ignore
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    """
    Send an email through Gmail.
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        message: Email body content
        cc_email: Optional CC email address
    """
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        # Get credentials from environment variables
        gmail_user = os.getenv("GMAIL_USER")
        gmail_password = os.getenv("GMAIL_APP_PASSWORD")  # Use App Password, not regular password
        
        if not gmail_user or not gmail_password:
            logging.error("Gmail credentials not found in environment variables")
            return "Email sending failed: Gmail credentials not configured."
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add CC if provided
        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)
        
        # Attach message body
        msg.attach(MIMEText(message, 'plain'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Enable TLS encryption
        server.login(gmail_user, gmail_password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(gmail_user, recipients, text)
        server.quit()
        
        logging.info(f"Email sent successfully to {to_email}")
        return f"Email sent successfully to {to_email}"
        
    except smtplib.SMTPAuthenticationError:
        logging.error("Gmail authentication failed")
        return "Email sending failed: Authentication error. Please check your Gmail credentials."
    except smtplib.SMTPException as e:
        logging.error(f"SMTP error occurred: {e}")
        return f"Email sending failed: SMTP error - {str(e)}"
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        return f"An error occurred while sending email: {str(e)}"