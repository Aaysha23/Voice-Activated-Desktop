# Jarvis Voice Assistant - Complete Single File Version
# This file combines all modules into a single comprehensive file

import datetime
import os
import sys
import time
import wikipedia 
import requests 
from bs4 import BeautifulSoup 
import webbrowser
import glob
import json
import platform
import subprocess
import re
import random
import shutil
from typing import List, Dict, Union, Optional, Tuple, Any
import threading
import queue
import logging
from urllib.parse import quote, urlparse

# Set the path for Google Cloud credentials
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = "credentials.json"


# Import Google API modules for Gmail functionality
try:
    from googleapiclient.discovery import build # type: ignore
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    import pickle
    import base64
    from email.mime.text import MIMEText
    from email.mime.multipart import MIMEMultipart
    from email.mime.base import MIMEBase
    from email import encoders
    GMAIL_API_AVAILABLE = True
except ImportError:
    print("Google API modules not available. Gmail functionality may be limited.")
    GMAIL_API_AVAILABLE = False

# ===============================
# Configuration Settings
# ===============================

# User settings
USER_NAME = "User"

# Application paths (simulated for Replit environment)
APPLICATIONS = [
    {"name": "Chrome", "path": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe", "process": "chrome.exe", "keyword": "chrome"},
    {"name": "VS Code", "path": "C:\\Users\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe", "process": "Code.exe", "keyword": "vs code"},
    {"name": "PyCharm", "path": "C:\\Program Files\\JetBrains\\PyCharm Community Edition\\bin\\pycharm64.exe", "process": "pycharm64.exe", "keyword": "pycharm"},
    {"name": "Brave", "path": "C:\\Program Files\\BraveSoftware\\Brave-Browser\\Application\\brave.exe", "process": "brave.exe", "keyword": "brave"}
]

# Directory paths (adjusted for Replit)
SCREENSHOT_DIR = "./screenshots"
MUSIC_DIR = "./music"

# ===============================
# Speech Engine Module
# ===============================

class SpeechEngine:
    """Handles all speech-related operations"""
    
    def __init__(self, language='en-US'):
        """Initialize text-to-speech engine with language support
        
        Args:
            language (str, optional): Language code for speech recognition and TTS.
                Supported formats: 'en-US', 'es-ES', 'fr-FR', 'de-DE', 'it-IT', 
                'ja-JP', 'ko-KR', 'pt-BR', 'ru-RU', 'zh-CN', etc.
        """
        print("\n🔊 Initializing Speech Engine")
        # Store the language setting
        self.language = language
        
        try:
            # Initialize text-to-speech engine
            import pyttsx3
            self.engine = pyttsx3.init()
            
            # Default voice configurations
            self.engine.setProperty('rate', 180)  # Speed of speech
            
            # Try to set voice based on language if possible
            voices = self.engine.getProperty('voices')
            
            # Language code to voice mapping
            lang_voice_map = {
                'en': 'english',
                'es': 'spanish',
                'fr': 'french',
                'de': 'german',
                'it': 'italian',
                'ja': 'japanese',
                'ko': 'korean',
                'pt': 'portuguese',
                'ru': 'russian',
                'zh': 'chinese',
            }
            
            # Get base language code (first 2 chars)
            base_lang = language.split('-')[0].lower()
            voice_keyword = lang_voice_map.get(base_lang, 'english')
            
            # Try to find a matching voice
            for voice in voices:
                if voice_keyword in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    print(f"Set voice to: {voice.name}")
                    break
            
            self.use_voice = True
            print(f"Voice engine initialized successfully using language: {language}")
        except Exception as e:
            print(f"Error initializing voice engine: {str(e)}")
            print("Falling back to text-based mode")
            self.use_voice = False
        
    def speak(self, text):
        """Convert text to speech"""
        print(f"Jarvis: {text}")
        
        if self.use_voice:
            try:
                self.engine.say(text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"Error with voice output: {str(e)}")
                # Fall back to text-only if voice fails
                time.sleep(len(text) * 0.05)
        else:
            # Text-only mode with a small delay to make it feel more natural
            time.sleep(len(text) * 0.05)
        
    def take_command(self):
        """Listen for voice commands and convert to text"""
        print("\nListening....")
        
        # Check if we should use voice recognition
        if self.use_voice:
            try:
                import speech_recognition as sr
                recognizer = sr.Recognizer()
                
                with sr.Microphone() as source:
                    print("🎤 Listening...")
                    # Increased pause threshold for better command detection
                    recognizer.pause_threshold = 2.0
                    # Longer ambient noise adjustment for better accuracy
                    recognizer.adjust_for_ambient_noise(source, duration=1.5)
                    # Increased timeout and phrase time for longer commands
                    audio = recognizer.listen(source, timeout=15, phrase_time_limit=10)
                
                try:
                    print("🔍 Recognizing...")
                    # Get language setting from config or default to English
                    language = getattr(self, 'language', 'en-US')
                    query = recognizer.recognize_google(audio, language=language)
                    print(f"🗣️ User said: {query}")
                    return query.lower()
                except sr.UnknownValueError:
                    print("Sorry, I didn't catch that")
                    return "None"
                except sr.RequestError:
                    print("Sorry, speech service is down")
                    return "None"
                    
            except Exception as e:
                print(f"Error with voice recognition: {str(e)}")
                print("Falling back to text input")
                # If voice recognition fails, fall back to text input
                self.use_voice = False
        
        # Text input fallback
        try:
            print("Please type your command below:")
            user_input = input("Your command: ").strip().lower()
            
            if user_input:
                print(f"Processing command: {user_input}")
                return user_input
            else:
                return "None"
                
        except KeyboardInterrupt:
            print("\nCommand input interrupted.")
            return "exit"
            
        except Exception as e:
            print(f"Error during command input: {str(e)}")
            return "None"

# ===============================
# Web Automation Module
# ===============================

class WebAutomation:
    """Handles all web browser related operations"""
    
    def __init__(self, speech_engine):
        """Initialize with speech engine for feedback"""
        self.speech_engine = speech_engine
        
    def open_website(self, url):
        """Open a website in the default browser"""
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
            
        try:
            self.speech_engine.speak(f"Opening {url} in your browser")
            webbrowser.open(url)
        except Exception as e:
            print(f"Error opening website: {str(e)}")
            self.speech_engine.speak(f"I encountered an error while trying to open {url}")
        
    def search_youtube(self, query):
        """Search for a query on YouTube"""
        self.speech_engine.speak(f"Searching YouTube for {query}")
        search_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
        try:
            webbrowser.open(search_url)
        except Exception as e:
            print(f"Error opening YouTube search: {str(e)}")
            self.speech_engine.speak("I encountered an error while searching YouTube")
    
    def open_youtube(self):
        """Open YouTube homepage"""
        self.speech_engine.speak("Opening YouTube")
        self.open_website("youtube.com")
        
    def close_youtube(self):
        """Close YouTube tab or window"""
        self.speech_engine.speak("Closing YouTube")
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            # Different key combinations based on OS
            import platform
            if platform.system() == "Darwin":  # macOS
                keyboard.press_and_release('command+w')  # Close tab
            else:  # Windows/Linux
                keyboard.press_and_release('alt+f4')  # Close window
                
            print("Closed YouTube window/tab")
        except ImportError:
            # If keyboard module is not available, simulate the action
            print("Keyboard module not available. YouTube close operation is simulated.")
            print("[SIMULATION] Closed YouTube using keyboard shortcut")
            self.speech_engine.speak("YouTube would be closed (simulated)")
        except Exception as e:
            print(f"Error closing YouTube: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to close YouTube")
    
    def search_google(self, query):
        """Search for a query on Google"""
        self.speech_engine.speak(f"Searching Google for {query}")
        search_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        try:
            webbrowser.open(search_url)
        except Exception as e:
            print(f"Error opening Google search: {str(e)}")
            self.speech_engine.speak("I encountered an error while searching Google")
    
    def open_google(self):
        """Open Google homepage"""
        self.speech_engine.speak("Opening Google")
        self.open_website("google.com")
    
    def youtube_automation(self):
        """Control YouTube with voice commands"""
        self.speech_engine.speak("YouTube automation activated. What would you like to do?")
        command = self.speech_engine.take_command()
        
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            if "pause" in command or "play" in command:
                self.speech_engine.speak("Pausing/playing video")
                keyboard.press_and_release('space')
            elif "full screen" in command:
                self.speech_engine.speak("Switching to full screen")
                keyboard.press_and_release('f')
            elif "mute" in command:
                self.speech_engine.speak("Muting video")
                keyboard.press_and_release('m')
            elif "skip" in command or "forward" in command:
                self.speech_engine.speak("Skipping forward")
                keyboard.press_and_release('l')  # YouTube shortcut to skip forward
            elif "back" in command or "rewind" in command:
                self.speech_engine.speak("Rewinding video")
                keyboard.press_and_release('j')  # YouTube shortcut to rewind
            elif "restart" in command:
                self.speech_engine.speak("Restarting video")
                keyboard.press_and_release('0')  # YouTube shortcut to restart
            else:
                self.speech_engine.speak("Command not recognized for YouTube control")
                
        except ImportError:
            # If keyboard module is not available, simulate the actions
            print("Keyboard module not available. YouTube automation is simulated.")
            if "pause" in command or "play" in command:
                self.speech_engine.speak("Pausing/playing video (simulated)")
                print("[SIMULATION] Pressed spacebar to pause/play YouTube video")
            elif "full screen" in command:
                self.speech_engine.speak("Switching to full screen (simulated)")
                print("[SIMULATION] Pressed 'f' key for full screen")
            elif "mute" in command:
                self.speech_engine.speak("Muting video (simulated)")
                print("[SIMULATION] Pressed 'm' key to mute")
            elif "skip" in command or "forward" in command:
                self.speech_engine.speak("Skipping forward (simulated)")
                print("[SIMULATION] Pressed 'l' key to skip forward")
            elif "back" in command or "rewind" in command:
                self.speech_engine.speak("Rewinding video (simulated)")
                print("[SIMULATION] Pressed 'j' key to rewind")
            elif "restart" in command:
                self.speech_engine.speak("Restarting video (simulated)")
                print("[SIMULATION] Pressed '0' key to restart")
            else:
                self.speech_engine.speak("Command not recognized for YouTube control")
        
        except Exception as e:
            print(f"Error in YouTube automation: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to control YouTube")
    
    def open_gmail(self):
        """Open Gmail in the default browser"""
        self.speech_engine.speak("Opening Gmail")
        self.open_website("mail.google.com")
    
    def open_google_drive(self):
        """Open Google Drive in the default browser"""
        self.speech_engine.speak("Opening Google Drive")
        self.open_website("drive.google.com")
    
    def open_calendar(self):
        """Open Google Calendar in the default browser"""
        self.speech_engine.speak("Opening Google Calendar")
        self.open_website("calendar.google.com")
    
    def open_settings(self, setting_type=None):
        """Open system settings or specific settings page
        
        Args:
            setting_type (str, optional): Type of settings to open (e.g., 'wifi', 'bluetooth')
        """
        self.speech_engine.speak(f"Opening {'system' if not setting_type else setting_type} settings")
        
        try:
            if sys.platform == "win32":  # Windows
                if setting_type:
                    setting_type = setting_type.lower()
                    if setting_type == "wifi" or setting_type == "network":
                        os.system("start ms-settings:network-wifi")
                    elif setting_type == "bluetooth":
                        os.system("start ms-settings:bluetooth")
                    elif setting_type == "display":
                        os.system("start ms-settings:display")
                    elif setting_type == "sound":
                        os.system("start ms-settings:sound")
                    elif setting_type == "privacy":
                        os.system("start ms-settings:privacy")
                    else:
                        os.system("start ms-settings:")
                else:
                    os.system("start ms-settings:")
            elif sys.platform == "darwin":  # macOS
                if setting_type:
                    setting_type = setting_type.lower()
                    if setting_type == "wifi" or setting_type == "network":
                        os.system("open /System/Library/PreferencePanes/Network.prefPane")
                    elif setting_type == "bluetooth":
                        os.system("open /System/Library/PreferencePanes/Bluetooth.prefPane")
                    elif setting_type == "display":
                        os.system("open /System/Library/PreferencePanes/Displays.prefPane")
                    elif setting_type == "sound":
                        os.system("open /System/Library/PreferencePanes/Sound.prefPane")
                    else:
                        os.system("open 'x-apple.systempreferences:'")
                else:
                    os.system("open 'x-apple.systempreferences:'")
            else:  # Linux (assuming GNOME)
                if setting_type:
                    setting_type = setting_type.lower()
                    if setting_type == "wifi" or setting_type == "network":
                        os.system("gnome-control-center network")
                    elif setting_type == "bluetooth":
                        os.system("gnome-control-center bluetooth")
                    elif setting_type == "display":
                        os.system("gnome-control-center display")
                    elif setting_type == "sound":
                        os.system("gnome-control-center sound")
                    else:
                        os.system("gnome-control-center")
                else:
                    os.system("gnome-control-center")
                    
            print(f"Opened {'system' if not setting_type else setting_type} settings")
        except Exception as e:
            print(f"Error opening settings: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to open settings")
                
    def chrome_automation(self):
        """Control Chrome browser with voice commands"""
        self.speech_engine.speak("Chrome automation activated. What would you like to do?")
        command = self.speech_engine.take_command()
        
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            if "new tab" in command:
                self.speech_engine.speak("Opening new tab")
                keyboard.press_and_release('ctrl+t')
            elif "close tab" in command:
                self.speech_engine.speak("Closing current tab")
                keyboard.press_and_release('ctrl+w')
            elif "new window" in command:
                self.speech_engine.speak("Opening new window")
                keyboard.press_and_release('ctrl+n')
            elif "incognito" in command:
                self.speech_engine.speak("Opening incognito window")
                keyboard.press_and_release('ctrl+shift+n')
            elif "history" in command:
                self.speech_engine.speak("Opening history")
                keyboard.press_and_release('ctrl+h')
            elif "downloads" in command:
                self.speech_engine.speak("Opening downloads")
                keyboard.press_and_release('ctrl+j')
            elif "reopen" in command:
                self.speech_engine.speak("Reopening closed tab")
                keyboard.press_and_release('ctrl+shift+t')
            else:
                self.speech_engine.speak("Command not recognized for Chrome control")
                
        except ImportError:
            # If keyboard module is not available, simulate the actions
            print("Keyboard module not available. Chrome automation is simulated.")
            if "new tab" in command:
                self.speech_engine.speak("Opening new tab (simulated)")
                print("[SIMULATION] Pressed Ctrl+T to open new tab")
            elif "close tab" in command:
                self.speech_engine.speak("Closing current tab (simulated)")
                print("[SIMULATION] Pressed Ctrl+W to close current tab")
            elif "new window" in command:
                self.speech_engine.speak("Opening new window (simulated)")
                print("[SIMULATION] Pressed Ctrl+N to open new window")
            elif "incognito" in command:
                self.speech_engine.speak("Opening incognito window (simulated)")
                print("[SIMULATION] Pressed Ctrl+Shift+N to open incognito window")
            elif "history" in command:
                self.speech_engine.speak("Opening history (simulated)")
                print("[SIMULATION] Pressed Ctrl+H to open history")
            elif "downloads" in command:
                self.speech_engine.speak("Opening downloads (simulated)")
                print("[SIMULATION] Pressed Ctrl+J to open downloads")
            elif "reopen" in command:
                self.speech_engine.speak("Reopening closed tab (simulated)")
                print("[SIMULATION] Pressed Ctrl+Shift+T to reopen closed tab")
            else:
                self.speech_engine.speak("Command not recognized for Chrome control")
                
        except Exception as e:
            print(f"Error in Chrome automation: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to control Chrome")

# ===============================
# Gmail Handler Module
# ===============================

class GmailHandler:
    """Handles operations related to Gmail using Google API"""
    
    def __init__(self, speech_engine):
        """Initialize Gmail handler with speech engine for feedback
        
        Args:
            speech_engine: Instance of SpeechEngine for text-to-speech feedback
        """
        self.speech_engine = speech_engine
        
        # Gmail API scopes
        self.SCOPES = ['https://www.googleapis.com/auth/gmail.readonly',
                       'https://www.googleapis.com/auth/gmail.send',
                       'https://www.googleapis.com/auth/gmail.compose']
        
        # Credentials file paths
        self.credentials_file = 'credentials.json'  # Downloaded from Google Cloud Console
        self.token_file = 'token.pickle'  # For storing authorized user credentials
        
        # Service variable for Gmail API
        self.service = None
        
        # Create directory for storing emails if it doesn't exist
        os.makedirs('emails', exist_ok=True)
        
        print("📧 Initializing Gmail Handler")
    
    def authenticate(self):
        """Authenticate with Gmail API
        
        Returns:
            bool: True if authentication succeeded, False otherwise
        """
        try:
            # Check if Gmail API libraries are available
            if 'GMAIL_API_AVAILABLE' in globals() and not GMAIL_API_AVAILABLE:
                self.speech_engine.speak("Gmail API libraries are not installed. Please install the required dependencies.")
                print("Gmail API libraries not available. Install google-api-python-client, google-auth-httplib2, and google-auth-oauthlib")
                return False
                
            creds = None
            
            # Check if token file exists
            if os.path.exists(self.token_file):
                with open(self.token_file, 'rb') as token:
                    creds = pickle.load(token)
            
            # If no credentials or credentials expired
            if not creds or not creds.valid:
                if creds and creds.expired and creds.refresh_token:
                    # Refresh expired credentials
                    creds.refresh(Request())
                else:
                    # If credentials.json doesn't exist
                    if not os.path.exists(self.credentials_file):
                        self.speech_engine.speak("Gmail API credentials file not found. Please set up Gmail API integration first.")
                        print("Error: credentials.json file not found.")
                        print("Please follow these steps to set up Gmail API:")
                        print("1. Go to Google Cloud Console (https://console.cloud.google.com/)")
                        print("2. Create a new project")
                        print("3. Enable the Gmail API")
                        print("4. Configure the OAuth consent screen")
                        print("5. Create OAuth credentials and download as credentials.json")
                        print("6. Place the credentials.json file in the project root directory")
                        return False
                    
                    # Create flow for OAuth authentication
                    flow = InstalledAppFlow.from_client_secrets_file(
                        self.credentials_file, self.SCOPES)
                    creds = flow.run_local_server(port=0)
                
                # Save credentials for future use
                with open(self.token_file, 'wb') as token:
                    pickle.dump(creds, token)
            
            # Create Gmail API service
            self.service = build('gmail', 'v1', credentials=creds)
            print("✅ Successfully authenticated with Gmail API")
            return True
        except Exception as e:
            print(f"Error authenticating with Gmail API: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to authenticate with Gmail")
            return False
    
    def read_emails(self, max_results=5, query=''):
        """Read recent emails from Gmail inbox
        
        Args:
            max_results (int): Maximum number of emails to retrieve
            query (str): Query string to filter emails (e.g., 'is:unread')
            
        Returns:
            list: List of email objects with subject, sender, and snippet
        """
        if not self.service:
            if not self.authenticate():
                return []
        
        try:
            # Get list of messages
            results = self.service.users().messages().list(
                userId='me', q=query, maxResults=max_results).execute()
            messages = results.get('messages', [])
            
            if not messages:
                self.speech_engine.speak("No emails found matching your criteria")
                print("No emails found.")
                return []
            
            emails = []
            for message in messages:
                # Get full message details
                msg = self.service.users().messages().get(
                    userId='me', id=message['id']).execute()
                
                # Extract headers
                headers = msg['payload']['headers']
                subject = "No Subject"
                sender = "Unknown"
                
                for header in headers:
                    if header['name'] == 'Subject':
                        subject = header['value']
                    if header['name'] == 'From':
                        sender = header['value']
                
                # Extract snippet
                snippet = msg.get('snippet', 'No preview available')
                
                # Add to emails list
                emails.append({
                    'id': message['id'],
                    'subject': subject,
                    'sender': sender,
                    'snippet': snippet
                })
            
            return emails
            
        except Exception as e:
            self.speech_engine.speak("I encountered an error while trying to read your emails")
            print(f"Error reading emails: {str(e)}")
            return []
    
    def send_email(self, to, subject, body, attachment_path=None):
        """Send an email through Gmail
        
        Args:
            to (str): Recipient email address
            subject (str): Email subject
            body (str): Email body content
            attachment_path (str, optional): Path to file attachment
            
        Returns:
            bool: True if email was sent successfully, False otherwise
        """
        if not self.service:
            if not self.authenticate():
                return False
        
        try:
            # Create message
            message = MIMEMultipart()
            message['to'] = to
            message['subject'] = subject
            
            # Add body to email
            message.attach(MIMEText(body))
            
            # Add attachment if provided
            if attachment_path and os.path.exists(attachment_path):
                content_type, encoding = 'application/octet-stream', None
                main_type, sub_type = content_type.split('/', 1)
                
                with open(attachment_path, 'rb') as fp:
                    attachment = MIMEBase(main_type, sub_type)
                    attachment.set_payload(fp.read())
                    encoders.encode_base64(attachment)
                    attachment.add_header('Content-Disposition', 'attachment', 
                                        filename=os.path.basename(attachment_path))
                    message.attach(attachment)
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send message
            sent_message = self.service.users().messages().send(
                userId='me', body={'raw': raw_message}).execute()
                
            self.speech_engine.speak("Email sent successfully")
            print(f"Email sent with message ID: {sent_message['id']}")
            return True
            
        except Exception as e:
            self.speech_engine.speak("I encountered an error while trying to send your email")
            print(f"Error sending email: {str(e)}")
            return False
    
    def get_email_content(self, email_id):
        """Get the full content of a specific email
        
        Args:
            email_id (str): Email ID to retrieve
            
        Returns:
            dict: Email content with subject, sender, body, and attachments
        """
        if not self.service:
            if not self.authenticate():
                return None
        
        try:
            # Get full message details
            msg = self.service.users().messages().get(
                userId='me', id=email_id, format='full').execute()
            
            # Extract headers
            headers = msg['payload']['headers']
            subject = "No Subject"
            sender = "Unknown"
            date = "Unknown"
            
            for header in headers:
                if header['name'] == 'Subject':
                    subject = header['value']
                if header['name'] == 'From':
                    sender = header['value']
                if header['name'] == 'Date':
                    date = header['value']
            
            # Extract body
            body = self._get_email_body(msg['payload'])
            
            # Save attachments to file
            attachments = self._extract_attachments(msg['payload'], email_id)
            
            # Create email content dictionary
            email_content = {
                'id': email_id,
                'subject': subject,
                'sender': sender,
                'date': date,
                'body': body,
                'attachments': attachments
            }
            
            return email_content
            
        except Exception as e:
            self.speech_engine.speak("I encountered an error while trying to retrieve the email content")
            print(f"Error getting email content: {str(e)}")
            return None
    
    def _get_email_body(self, payload):
        """Extract the email body from the payload
        
        Args:
            payload (dict): Gmail API message payload
            
        Returns:
            str: Email body text
        """
        body = ""
        
        # Check if the payload has parts
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        text = base64.urlsafe_b64decode(part['body']['data']).decode()
                        body += text
                else:
                    body += self._get_email_body(part)
        else:
            # No parts, check if body contains data
            if 'body' in payload and 'data' in payload['body']:
                text = base64.urlsafe_b64decode(payload['body']['data']).decode()
                body += text
        
        return body
    
    def _extract_attachments(self, payload, email_id):
        """Extract attachments from email
        
        Args:
            payload (dict): Gmail API message payload
            email_id (str): Email ID for organizing attachments
            
        Returns:
            list: List of attachment filenames
        """
        attachments = []
        
        # Create directory for this email's attachments
        attachment_dir = os.path.join('emails', email_id)
        os.makedirs(attachment_dir, exist_ok=True)
        
        # Function to recursively process parts
        def process_parts(part):
            if 'parts' in part:
                for subpart in part['parts']:
                    process_parts(subpart)
            
            if part.get('filename') and part['filename'].strip():
                # Has attachment
                filename = part['filename']
                attachment_id = part['body']['attachmentId']
                
                # Get attachment data
                attachment = self.service.users().messages().attachments().get(
                    userId='me', messageId=email_id, id=attachment_id).execute()
                
                # Decode and save file
                file_data = base64.urlsafe_b64decode(attachment['data'])
                filepath = os.path.join(attachment_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(file_data)
                
                attachments.append(filepath)
        
        # Start processing parts
        if 'parts' in payload:
            for part in payload['parts']:
                process_parts(part)
        
        return attachments
    
    def compose_email(self):
        """Interactive method to compose an email through voice commands
        
        Returns:
            tuple: (to, subject, body) email components, or (None, None, None) if cancelled
        """
        self.speech_engine.speak("Let's compose an email. Who would you like to send it to?")
        print("Who would you like to send the email to? (Say 'cancel' to abort)")
        
        # Get recipient
        recipient = input("Enter the recipient's email address: ")
        if recipient.lower() == 'cancel':
            self.speech_engine.speak("Email composition cancelled")
            return None, None, None
        
        # Get subject
        self.speech_engine.speak("What should be the subject of the email?")
        print("What should be the subject of the email? (Say 'cancel' to abort)")
        subject = input("Enter the subject: ")
        if subject.lower() == 'cancel':
            self.speech_engine.speak("Email composition cancelled")
            return None, None, None
        
        # Get body
        self.speech_engine.speak("What message would you like to send?")
        print("What message would you like to send? (Say 'cancel' to abort)")
        body = input("Enter the message body (type 'END' on a new line when finished):\n")
        if body.lower() == 'cancel':
            self.speech_engine.speak("Email composition cancelled")
            return None, None, None
        
        # Review email
        self.speech_engine.speak("Here's your email. Would you like to send it?")
        print("\n--- Email Preview ---")
        print(f"To: {recipient}")
        print(f"Subject: {subject}")
        print(f"Body:\n{body}")
        print("--------------------\n")
        
        return recipient, subject, body

# ===============================
# Document Handler Module
# ===============================

class DocumentHandler:
    """Handles document operations for Word, PowerPoint, and other Office applications"""
    
    def __init__(self, speech_engine):
        """Initialize with speech engine for feedback"""
        self.speech_engine = speech_engine
        
        # Document-related paths and settings (OS-specific)
        self._platform = platform.system()
        
        # Track currently open documents
        self.current_document = None
        self.current_document_type = None
        
        # Default Office app paths
        if self._platform == "Windows":
            self.office_paths = {
                'word': 'C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE',
                'powerpoint': 'C:\\Program Files\\Microsoft Office\\root\\Office16\\POWERPNT.EXE',
                'excel': 'C:\\Program Files\\Microsoft Office\\root\\Office16\\EXCEL.EXE',
                'outlook': 'C:\\Program Files\\Microsoft Office\\root\\Office16\\OUTLOOK.EXE'
            }
            # Default document locations
            self.document_locations = {
                'documents': os.path.join(os.path.expanduser('~'), 'Documents'),
                'downloads': os.path.join(os.path.expanduser('~'), 'Downloads'),
                'desktop': os.path.join(os.path.expanduser('~'), 'Desktop')
            }
        elif self._platform == "Darwin":  # macOS
            self.office_paths = {
                'word': '/Applications/Microsoft Word.app',
                'powerpoint': '/Applications/Microsoft PowerPoint.app',
                'excel': '/Applications/Microsoft Excel.app',
                'outlook': '/Applications/Microsoft Outlook.app'
            }
            # Default document locations
            self.document_locations = {
                'documents': os.path.join(os.path.expanduser('~'), 'Documents'),
                'downloads': os.path.join(os.path.expanduser('~'), 'Downloads'),
                'desktop': os.path.join(os.path.expanduser('~'), 'Desktop')
            }
        else:  # Linux or other
            self.office_paths = {
                'word': 'libreoffice --writer',
                'powerpoint': 'libreoffice --impress',
                'excel': 'libreoffice --calc',
                'outlook': 'thunderbird'
            }
            # Default document locations
            self.document_locations = {
                'documents': os.path.join(os.path.expanduser('~'), 'Documents'),
                'downloads': os.path.join(os.path.expanduser('~'), 'Downloads'),
                'desktop': os.path.join(os.path.expanduser('~'), 'Desktop')
            }
    
    def _extract_document_name(self, command):
        """Extract document name from voice command
        
        Args:
            command (str): The voice command containing document name
            
        Returns:
            str: Extracted document name or None if not found
        """
        # Try to extract document name when mentioned by name
        if "called" in command or "named" in command:
            for marker in ["called", "named"]:
                if marker in command:
                    parts = command.split(marker, 1)
                    if len(parts) > 1:
                        doc_name = parts[1].strip()
                        # Remove filler words at the beginning
                        for filler in ["the", "a", "an"]:
                            if doc_name.startswith(f"{filler} "):
                                doc_name = doc_name[len(filler)+1:].strip()
                        return doc_name
        
        # Try to match common document extensions
        words = command.split()
        for word in words:
            if word.endswith(('.docx', '.doc', '.pptx', '.ppt', '.xlsx', '.xls', '.pdf', '.txt')):
                return word
                
        # Try to find quoted text
        match = re.search(r'"([^"]*)"', command)
        if match:
            return match.group(1)
            
        return None
            
    def _extract_location(self, command):
        """Extract document location from voice command
        
        Args:
            command (str): The voice command containing location info
            
        Returns:
            str: Path to the location or default documents folder
        """
        location = self.document_locations['documents']  # Default location
        
        # Check for specific locations mentioned in the command
        if "in" in command:
            parts = command.split("in", 1)
            if len(parts) > 1:
                location_part = parts[1].strip()
                
                for key, path in self.document_locations.items():
                    if key in location_part.lower():
                        return path
                        
                # Check if it's a specific path
                if os.path.exists(location_part):
                    return location_part
                    
        return location
    
    def open_word(self, document_name=None):
        """Open Microsoft Word, optionally with a specific document
        
        Args:
            document_name (str, optional): Name of the document to open
        """
        try:
            app_path = self.office_paths['word']
            
            if document_name:
                self.speech_engine.speak(f"Opening {document_name} in Word")
                
                # Look for the document in known locations
                document_path = None
                for location in self.document_locations.values():
                    possible_path = os.path.join(location, document_name)
                    
                    # Try adding extensions if none provided
                    if not document_name.endswith(('.doc', '.docx')):
                        for ext in ['.docx', '.doc']:
                            if os.path.exists(possible_path + ext):
                                document_path = possible_path + ext
                                break
                    else:
                        if os.path.exists(possible_path):
                            document_path = possible_path
                            break
                
                if document_path:
                    if self._platform == "Windows":
                        os.system(f'start "" "{app_path}" "{document_path}"')
                    elif self._platform == "Darwin":  # macOS
                        os.system(f'open -a "{app_path}" "{document_path}"')
                    else:  # Linux
                        os.system(f'{app_path} "{document_path}"')
                    
                    self.current_document = document_path
                    self.current_document_type = 'word'
                else:
                    self.speech_engine.speak(f"I couldn't find the document {document_name}")
            else:
                self.speech_engine.speak("Opening Microsoft Word")
                if self._platform == "Windows":
                    os.system(f'start "" "{app_path}"')
                elif self._platform == "Darwin":  # macOS
                    os.system(f'open -a "{app_path}"')
                else:  # Linux
                    os.system(app_path)
        except Exception as e:
            print(f"Error opening Word: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to open Word")
    
    def open_powerpoint(self, presentation_name=None):
        """Open Microsoft PowerPoint, optionally with a specific presentation
        
        Args:
            presentation_name (str, optional): Name of the presentation to open
        """
        try:
            app_path = self.office_paths['powerpoint']
            
            if presentation_name:
                self.speech_engine.speak(f"Opening {presentation_name} in PowerPoint")
                
                # Look for the presentation in known locations
                presentation_path = None
                for location in self.document_locations.values():
                    possible_path = os.path.join(location, presentation_name)
                    
                    # Try adding extensions if none provided
                    if not presentation_name.endswith(('.ppt', '.pptx')):
                        for ext in ['.pptx', '.ppt']:
                            if os.path.exists(possible_path + ext):
                                presentation_path = possible_path + ext
                                break
                    else:
                        if os.path.exists(possible_path):
                            presentation_path = possible_path
                            break
                
                if presentation_path:
                    if self._platform == "Windows":
                        os.system(f'start "" "{app_path}" "{presentation_path}"')
                    elif self._platform == "Darwin":  # macOS
                        os.system(f'open -a "{app_path}" "{presentation_path}"')
                    else:  # Linux
                        os.system(f'{app_path} "{presentation_path}"')
                    
                    self.current_document = presentation_path
                    self.current_document_type = 'powerpoint'
                else:
                    self.speech_engine.speak(f"I couldn't find the presentation {presentation_name}")
            else:
                self.speech_engine.speak("Opening Microsoft PowerPoint")
                if self._platform == "Windows":
                    os.system(f'start "" "{app_path}"')
                elif self._platform == "Darwin":  # macOS
                    os.system(f'open -a "{app_path}"')
                else:  # Linux
                    os.system(app_path)
        except Exception as e:
            print(f"Error opening PowerPoint: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to open PowerPoint")
            
    def open_excel(self, workbook_name=None):
        """Open Microsoft Excel, optionally with a specific workbook
        
        Args:
            workbook_name (str, optional): Name of the workbook to open
        """
        try:
            app_path = self.office_paths['excel']
            
            if workbook_name:
                self.speech_engine.speak(f"Opening {workbook_name} in Excel")
                
                # Look for the workbook in known locations
                workbook_path = None
                for location in self.document_locations.values():
                    possible_path = os.path.join(location, workbook_name)
                    
                    # Try adding extensions if none provided
                    if not workbook_name.endswith(('.xls', '.xlsx')):
                        for ext in ['.xlsx', '.xls']:
                            if os.path.exists(possible_path + ext):
                                workbook_path = possible_path + ext
                                break
                    else:
                        if os.path.exists(possible_path):
                            workbook_path = possible_path
                            break
                
                if workbook_path:
                    if self._platform == "Windows":
                        os.system(f'start "" "{app_path}" "{workbook_path}"')
                    elif self._platform == "Darwin":  # macOS
                        os.system(f'open -a "{app_path}" "{workbook_path}"')
                    else:  # Linux
                        os.system(f'{app_path} "{workbook_path}"')
                    
                    self.current_document = workbook_path
                    self.current_document_type = 'excel'
                else:
                    self.speech_engine.speak(f"I couldn't find the workbook {workbook_name}")
            else:
                self.speech_engine.speak("Opening Microsoft Excel")
                if self._platform == "Windows":
                    os.system(f'start "" "{app_path}"')
                elif self._platform == "Darwin":  # macOS
                    os.system(f'open -a "{app_path}"')
                else:  # Linux
                    os.system(app_path)
        except Exception as e:
            print(f"Error opening Excel: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to open Excel")
    
    def close_document(self):
        """Close the currently active document"""
        self.speech_engine.speak("Closing the current document")
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            # Different key combinations based on OS
            if self._platform == "Darwin":  # macOS
                keyboard.press_and_release('command+w')  # Close document
            else:  # Windows/Linux
                keyboard.press_and_release('ctrl+w')  # Close document
                
            print("Closed current document")
            self.current_document = None
            self.current_document_type = None
        except ImportError:
            # If keyboard module is not available, simulate the action
            print("Keyboard module not available. Document close operation is simulated.")
            print("[SIMULATION] Closed document using keyboard shortcut")
            self.speech_engine.speak("Document would be closed (simulated)")
            self.current_document = None
            self.current_document_type = None
        except Exception as e:
            print(f"Error closing document: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to close the document")
            
    def save_document(self, file_name=None):
        """Save the currently active document
        
        Args:
            file_name (str, optional): Name to save the file as
        """
        self.speech_engine.speak("Saving the current document")
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            # First, use Ctrl+S/Cmd+S to bring up Save dialog
            if self._platform == "Darwin":  # macOS
                keyboard.press_and_release('command+s')
            else:  # Windows/Linux
                keyboard.press_and_release('ctrl+s')
            
            # If a new filename is provided, type it
            if file_name:
                time.sleep(1)  # Wait for the dialog to appear
                keyboard.write(file_name)
                time.sleep(0.5)
                keyboard.press_and_release('enter')
                
            print(f"Saved document as: {file_name if file_name else 'current name'}")
            
        except ImportError:
            # If keyboard module is not available, simulate the action
            print("Keyboard module not available. Document save operation is simulated.")
            print(f"[SIMULATION] Saved document as: {file_name if file_name else 'current name'}")
            self.speech_engine.speak(f"Document would be saved as {file_name if file_name else 'current name'} (simulated)")
        except Exception as e:
            print(f"Error saving document: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to save the document")
            
    def navigate_slides(self, direction="next"):
        """Navigate PowerPoint slides
        
        Args:
            direction (str): Direction to navigate ('next', 'previous', 'first', 'last')
        """
        if self.current_document_type != 'powerpoint' and self._is_presentation_active():
            self.speech_engine.speak("Please open a PowerPoint presentation first")
            return
            
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            if direction.lower() == "next":
                self.speech_engine.speak("Moving to next slide")
                keyboard.press_and_release('right') or keyboard.press_and_release('page down')
            elif direction.lower() == "previous":
                self.speech_engine.speak("Moving to previous slide")
                keyboard.press_and_release('left') or keyboard.press_and_release('page up')
            elif direction.lower() == "first":
                self.speech_engine.speak("Moving to first slide")
                keyboard.press_and_release('home')
            elif direction.lower() == "last":
                self.speech_engine.speak("Moving to last slide")
                keyboard.press_and_release('end')
            else:
                self.speech_engine.speak(f"Unknown direction: {direction}")
                
        except ImportError:
            # If keyboard module is not available, simulate the action
            print("Keyboard module not available. Slide navigation is simulated.")
            print(f"[SIMULATION] Navigated to {direction} slide")
            self.speech_engine.speak(f"Would navigate to {direction} slide (simulated)")
        except Exception as e:
            print(f"Error navigating slides: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to navigate slides")
            
    def start_presentation(self):
        """Start PowerPoint presentation in slideshow mode"""
        if self.current_document_type != 'powerpoint' and self._is_presentation_active():
            self.speech_engine.speak("Please open a PowerPoint presentation first")
            return
            
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            self.speech_engine.speak("Starting slideshow")
            if self._platform == "Darwin":  # macOS
                keyboard.press_and_release('command+shift+enter')
            else:  # Windows/Linux
                keyboard.press_and_release('f5')  # Start from beginning
                
        except ImportError:
            # If keyboard module is not available, simulate the action
            print("Keyboard module not available. Slideshow start is simulated.")
            print("[SIMULATION] Started slideshow mode")
            self.speech_engine.speak("Would start slideshow (simulated)")
        except Exception as e:
            print(f"Error starting slideshow: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to start the slideshow")
    
    def end_presentation(self):
        """End PowerPoint presentation slideshow"""
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            self.speech_engine.speak("Ending slideshow")
            keyboard.press_and_release('escape')
                
        except ImportError:
            # If keyboard module is not available, simulate the action
            print("Keyboard module not available. Slideshow end is simulated.")
            print("[SIMULATION] Ended slideshow mode")
            self.speech_engine.speak("Would end slideshow (simulated)")
        except Exception as e:
            print(f"Error ending slideshow: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to end the slideshow")
            
    def find_in_document(self, search_term):
        """Search for text in the current document
        
        Args:
            search_term (str): Text to search for
        """
        if not self.current_document:
            self.speech_engine.speak("Please open a document first")
            return
            
        try:
            # Try to import keyboard module for key press simulation
            import keyboard
            
            self.speech_engine.speak(f"Searching for {search_term}")
            
            # Press Ctrl+F/Cmd+F to open Find dialog
            if self._platform == "Darwin":  # macOS
                keyboard.press_and_release('command+f')
            else:  # Windows/Linux
                keyboard.press_and_release('ctrl+f')
                
            time.sleep(0.5)  # Wait for the dialog to appear
            keyboard.write(search_term)
            time.sleep(0.2)
            keyboard.press_and_release('enter')
                
        except ImportError:
            # If keyboard module is not available, simulate the action
            print("Keyboard module not available. Document search is simulated.")
            print(f"[SIMULATION] Searched for '{search_term}' in document")
            self.speech_engine.speak(f"Would search for {search_term} (simulated)")
        except Exception as e:
            print(f"Error searching document: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to search the document")
    
    def _is_presentation_active(self):
        """Check if a PowerPoint presentation is active
        
        Returns:
            bool: True if a PowerPoint presentation is active
        """
        # This would need platform-specific implementation 
        # Using a simplified check for now
        if self._platform == "Windows":
            try:
                import win32gui
                window_title = win32gui.GetWindowText(win32gui.GetForegroundWindow())
                return "PowerPoint" in window_title
            except:
                return self.current_document_type == 'powerpoint'
        else:
            # Simplified check for non-Windows platforms
            return self.current_document_type == 'powerpoint'

    def get_document_info(self):
        """Get information about the currently open document
        
        Returns:
            dict: Information about the current document
        """
        if not self.current_document:
            self.speech_engine.speak("No document is currently open")
            return None
            
        # Basic info
        file_name = os.path.basename(self.current_document)
        file_size = os.path.getsize(self.current_document) if os.path.exists(self.current_document) else "Unknown"
        file_type = self.current_document_type
        
        info = {
            "name": file_name,
            "path": self.current_document,
            "type": file_type,
            "size": f"{file_size // 1024} KB" if isinstance(file_size, int) else file_size
        }
        
        # Provide feedback
        self.speech_engine.speak(f"Current document is {file_name}, a {file_type} file")
        
        return info
        
    # Alias for compatibility with modular version
    def document_info(self):
        """Alias for get_document_info() for compatibility with modular version"""
        return self.get_document_info()

# ===============================
# System Controls Module
# ===============================

class SystemControls:
    """Handles system level operations and controls"""
    
    def __init__(self, speech_engine):
        """Initialize with speech engine for feedback"""
        self.speech_engine = speech_engine
        
        # Create screenshot directory if it doesn't exist
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        os.makedirs(MUSIC_DIR, exist_ok=True)
        
        # Set desktop directory for file operations
        self.desktop_dir = os.path.expanduser("~/Desktop")
        # Fallback to home directory if Desktop doesn't exist
        if not os.path.exists(self.desktop_dir):
            self.desktop_dir = os.path.expanduser("~")
    
    def open_application(self, app_name, app_path):
        """Open an application using its file path"""
        self.speech_engine.speak(f"Opening {app_name}")
        try:
            # Attempt to open the application
            if sys.platform == "win32":
                # Windows
                os.startfile(app_path)
            elif sys.platform == "darwin":
                # macOS
                os.system(f"open {app_path}")
            else:
                # Linux
                os.system(f"xdg-open {app_path}")
            print(f"Opened application: {app_name}")
        except Exception as e:
            print(f"Error opening application: {str(e)}")
            self.speech_engine.speak(f"I encountered an error while trying to open {app_name}")
    
    def close_application(self, app_name, process_name):
        """Close an application using its process name"""
        self.speech_engine.speak(f"Closing {app_name}")
        try:
            # Attempt to close the application
            if sys.platform == "win32":
                # Windows
                os.system(f"taskkill /F /IM {process_name}")
            else:
                # Unix-based systems (Linux, macOS)
                os.system(f"pkill -f {process_name}")
            print(f"Closed application: {app_name}")
        except Exception as e:
            print(f"Error closing application: {str(e)}")
            self.speech_engine.speak(f"I encountered an error while trying to close {app_name}")
    
    def take_screenshot(self):
        """Take a screenshot and save it to the configured directory"""
        self.speech_engine.speak("Taking a screenshot")
        screenshot_path = os.path.join(SCREENSHOT_DIR, f"screenshot_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
        
        try:
            # Try to import pyautogui for screenshot functionality
            import pyautogui
            screenshot = pyautogui.screenshot()
            screenshot.save(screenshot_path)
            self.speech_engine.speak(f"Screenshot saved to {os.path.basename(screenshot_path)}")
            print(f"Screenshot taken and saved to: {screenshot_path}")
        except ImportError:
            print("pyautogui not available. Screenshot functionality is simulated.")
            self.speech_engine.speak("I'm unable to take a real screenshot, but I've simulated the action.")
            print(f"[SIMULATION] Screenshot would be saved to: {screenshot_path}")
        except Exception as e:
            print(f"Error taking screenshot: {str(e)}")
            self.speech_engine.speak("I encountered an error while taking the screenshot")
            
        return screenshot_path
        
    def get_system_info(self):
        """Get information about the system"""
        self.speech_engine.speak("Retrieving system information")
        
        try:
            import platform
            import psutil
            
            # Get system information
            system = platform.system()
            release = platform.release()
            version = platform.version()
            processor = platform.processor()
            
            # Get memory information
            memory = psutil.virtual_memory()
            total_memory = round(memory.total / (1024**3), 2)  # Convert to GB
            available_memory = round(memory.available / (1024**3), 2)  # Convert to GB
            memory_percent = memory.percent
            
            # Get disk information
            disk = psutil.disk_usage('/')
            total_disk = round(disk.total / (1024**3), 2)  # Convert to GB
            used_disk = round(disk.used / (1024**3), 2)  # Convert to GB
            free_disk = round(disk.free / (1024**3), 2)  # Convert to GB
            disk_percent = disk.percent
            
            # Get CPU information
            cpu_count = psutil.cpu_count()
            cpu_percent = psutil.cpu_percent(interval=1)
            
            # Speak the information
            self.speech_engine.speak(f"Operating System: {system} {release}")
            self.speech_engine.speak(f"Processor: {processor}")
            self.speech_engine.speak(f"CPU Cores: {cpu_count}, Current Usage: {cpu_percent}%")
            self.speech_engine.speak(f"Memory: {available_memory} GB available out of {total_memory} GB, {memory_percent}% used")
            self.speech_engine.speak(f"Disk: {free_disk} GB free out of {total_disk} GB, {disk_percent}% used")
            
            # Print detailed information
            print("\n--- System Information ---")
            print(f"Operating System: {system} {release}")
            print(f"Version: {version}")
            print(f"Processor: {processor}")
            print(f"CPU Cores: {cpu_count}")
            print(f"CPU Usage: {cpu_percent}%")
            print(f"Memory: {available_memory} GB available out of {total_memory} GB ({memory_percent}% used)")
            print(f"Disk: {free_disk} GB free out of {total_disk} GB ({disk_percent}% used)")
            print("------------------------\n")
            
        except ImportError:
            print("psutil not available. System information functionality is simulated.")
            self.speech_engine.speak("I'm unable to get detailed system information.")
            
            # Get basic system information without psutil
            import platform
            system = platform.system()
            release = platform.release()
            processor = platform.processor()
            
            self.speech_engine.speak(f"Operating System: {system} {release}")
            self.speech_engine.speak(f"Processor: {processor}")
            
            print("\n--- Basic System Information ---")
            print(f"Operating System: {system} {release}")
            print(f"Processor: {processor}")
            print("------------------------\n")
            
        except Exception as e:
            print(f"Error getting system information: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to get system information")
    
    def lock_computer(self):
        """Lock the computer screen"""
        self.speech_engine.speak("Locking your computer")
        try:
            if sys.platform == "win32":
                # Windows
                try:
                    import ctypes
                    ctypes.windll.user32.LockWorkStation()
                    print("Computer locked successfully")
                except Exception as e:
                    print(f"Error locking Windows computer: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to lock your Windows computer")
            elif sys.platform == "darwin":
                # macOS
                try:
                    import subprocess
                    subprocess.call(['pmset', 'displaysleepnow'])
                    print("Computer locked successfully (macOS display sleep)")
                except Exception as e:
                    print(f"Error locking macOS computer: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to lock your Mac")
            else:
                # Linux (assuming GNOME)
                try:
                    import subprocess
                    subprocess.call(['gnome-screensaver-command', '--lock'])
                    print("Computer locked successfully (Linux GNOME)")
                except Exception as e:
                    print(f"Error locking Linux computer: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to lock your Linux computer")
        except Exception as e:
            print(f"General error locking computer: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to lock your computer")
        
        # For Replit environment, just simulate
        print("Note: This is a simulation in Replit. On a real system, the computer would be locked.")
        self.speech_engine.speak("This is a simulated environment. On your desktop, I would actually lock your computer.")
    
    def open_screen(self):
        """Open the screen (unlock or wake up the display)"""
        self.speech_engine.speak("Waking up your screen")
        try:
            if sys.platform == "win32":
                # Windows - Move mouse slightly to wake screen
                try:
                    import pyautogui
                    current_pos = pyautogui.position()
                    pyautogui.moveTo(current_pos[0] + 1, current_pos[1] + 1)
                    pyautogui.moveTo(current_pos[0], current_pos[1])  # Move back to original position
                    print("Screen awakened successfully (Windows)")
                except Exception as e:
                    print(f"Error waking Windows screen: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to wake your Windows screen")
            elif sys.platform == "darwin":
                # macOS
                try:
                    import subprocess
                    subprocess.call(['caffeinate', '-u', '-t', '1'])
                    print("Screen awakened successfully (macOS)")
                except Exception as e:
                    print(f"Error waking macOS screen: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to wake your Mac screen")
            else:
                # Linux
                try:
                    import subprocess
                    # Try different commands that might work on various Linux distributions
                    try:
                        subprocess.call(['xset', 'dpms', 'force', 'on'])
                        print("Screen awakened successfully (Linux X11)")
                    except Exception as inner_e:
                        print(f"Error waking Linux screen: {str(inner_e)}")
                        self.speech_engine.speak("I encountered an error while trying to wake your Linux screen")
                except Exception as e:
                    print(f"Error waking Linux screen: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to wake your Linux screen")
        except Exception as e:
            print(f"Error in open_screen: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to wake your screen")
        
        # For Replit environment, just simulate
        print("Note: This is a simulation in Replit. On a real system, the screen would be awakened.")
        self.speech_engine.speak("This is a simulated environment. On your desktop, I would actually wake up your screen.")
    
    def open_notepad(self):
        """Open notepad application"""
        self.speech_engine.speak("Opening notepad")
        try:
            if sys.platform == "win32":
                # Windows
                try:
                    import subprocess
                    subprocess.Popen("notepad.exe")
                    print("Notepad opened successfully (Windows)")
                except Exception as e:
                    print(f"Error opening Notepad on Windows: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to open Notepad")
            elif sys.platform == "darwin":
                # macOS - Open TextEdit (Mac's equivalent to Notepad)
                try:
                    import subprocess
                    subprocess.call(['open', '-a', 'TextEdit'])
                    print("TextEdit (Mac Notepad) opened successfully")
                except Exception as e:
                    print(f"Error opening TextEdit on macOS: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to open TextEdit")
            else:
                # Linux - Try common text editors
                try:
                    import subprocess
                    editors = ['gedit', 'kate', 'leafpad', 'mousepad', 'nano']
                    success = False
                    
                    for editor in editors:
                        try:
                            subprocess.Popen([editor])
                            print(f"{editor} (Linux Notepad) opened successfully")
                            success = True
                            break
                        except:
                            continue
                            
                    if not success:
                        print("Could not find a suitable text editor on Linux")
                        self.speech_engine.speak("I couldn't find a suitable text editor on your system")
                except Exception as e:
                    print(f"Error opening text editor on Linux: {str(e)}")
                    self.speech_engine.speak("I encountered an error while trying to open a text editor")
        except Exception as e:
            print(f"Error in open_notepad: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to open Notepad")
        
        # For Replit environment, just simulate
        print("Note: This is a simulation in Replit. On a real system, notepad would be opened.")
        self.speech_engine.speak("This is a simulated environment. On your desktop, I would actually open Notepad.")
        
    def play_music(self):
        """Play music from the configured directory or YouTube"""
        music_files = os.listdir(MUSIC_DIR) if os.path.exists(MUSIC_DIR) else []
        
        if music_files:
            # Get a music file (in a real implementation, this would be random)
            random_music = music_files[0]
            music_path = os.path.join(MUSIC_DIR, random_music)
            self.speech_engine.speak(f"Playing music: {random_music}")
            
            try:
                # Try to use system default player to play the music
                if sys.platform == "win32":
                    os.startfile(music_path)
                elif sys.platform == "darwin":  # macOS
                    os.system(f"open {music_path}")
                else:  # Linux
                    os.system(f"xdg-open {music_path}")
                print(f"Playing music file: {music_path}")
            except Exception as e:
                print(f"Error playing music: {str(e)}")
                self.speech_engine.speak("I encountered an error while trying to play music")
                
    def move_mouse(self, x=None, y=None):
        """Move the mouse cursor to specified coordinates
        
        Args:
            x (int, optional): X-coordinate position
            y (int, optional): Y-coordinate position
        """
        try:
            # Check if we're in test mode
            if hasattr(self.speech_engine, 'test_command'):
                self.speech_engine.speak(f"Moving mouse cursor to position ({x}, {y}) (TEST MODE)")
                print(f"[TEST MODE] Would move mouse cursor to position: ({x}, {y})")
                return
                
            self.speech_engine.speak(f"I'm sorry, I cannot control the mouse in this environment.")
            print(f"Would move mouse cursor to position ({x}, {y}) (not available in Replit)")
        except Exception as e:
            print(f"Error moving mouse: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to move the mouse.")
    
    def mouse_click(self, button="left", clicks=1):
        """Perform a mouse click
        
        Args:
            button (str, optional): Mouse button to click ('left', 'right', 'middle')
            clicks (int, optional): Number of clicks to perform
        """
        try:
            # Check if we're in test mode
            if hasattr(self.speech_engine, 'test_command'):
                self.speech_engine.speak(f"Performing {clicks} {button} click(s) (TEST MODE)")
                print(f"[TEST MODE] Would perform {clicks} {button} click(s)")
                return
                
            self.speech_engine.speak(f"I'm sorry, I cannot control the mouse in this environment.")
            print(f"Would perform {clicks} {button} click(s) (not available in Replit)")
        except Exception as e:
            print(f"Error with mouse click: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to click the mouse.")
    
    def mouse_scroll(self, direction="down", amount=3):
        """Scroll the mouse wheel
        
        Args:
            direction (str, optional): Direction to scroll ('up' or 'down')
            amount (int, optional): Amount to scroll
        """
        try:
            # Check if we're in test mode
            if hasattr(self.speech_engine, 'test_command'):
                self.speech_engine.speak(f"Scrolling {direction} by {amount} units (TEST MODE)")
                print(f"[TEST MODE] Would scroll {direction} by {amount} units")
                return
                
            self.speech_engine.speak(f"I'm sorry, I cannot control the mouse in this environment.")
            print(f"Would scroll {direction} by {amount} units (not available in Replit)")
        except Exception as e:
            print(f"Error with mouse scroll: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to scroll.")
            
    def get_mouse_position(self):
        """Get the current mouse position and report it
        
        Returns:
            tuple: (x, y) coordinates or None if not available
        """
        try:
            # Check if we're in test mode
            if hasattr(self.speech_engine, 'test_command'):
                # Mock position for test mode
                mock_position = (500, 500)
                self.speech_engine.speak(f"Current mouse position: {mock_position} (TEST MODE)")
                print(f"[TEST MODE] Mouse position would be: {mock_position}")
                return mock_position
                
            self.speech_engine.speak(f"I'm sorry, I cannot get the mouse position in this environment.")
            print(f"Would report current mouse position (not available in Replit)")
            return None
        except Exception as e:
            print(f"Error getting mouse position: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to get the mouse position.")
            return None
            
    def create_folder(self, folder_name=None, location="desktop"):
        """Create a new folder at the specified location
        
        Args:
            folder_name (str, optional): Name of the folder to create
            location (str, optional): Where to create the folder ('desktop', 'documents', etc.)
        """
        try:
            # Check if we're in test mode
            if hasattr(self.speech_engine, 'test_command'):
                test_folder = folder_name or "New Folder"
                test_location = self.desktop_dir if location == "desktop" else os.path.expanduser("~")
                self.speech_engine.speak(f"Creating folder {test_folder} on {location} (TEST MODE)")
                print(f"[TEST MODE] Would create folder: {test_folder} at {test_location}")
                return
            
            # Get folder name if not provided
            if not folder_name:
                self.speech_engine.speak("What should I name the folder?")
                folder_name = self.speech_engine.take_command()
                if not folder_name or folder_name.lower() == "none":
                    self.speech_engine.speak("I couldn't understand the folder name. Please try again.")
                    return
            
            # Determine the target location
            target_location = self.desktop_dir  # Default to desktop
            if location.lower() == "documents":
                target_location = os.path.expanduser("~/Documents")
            elif location.lower() == "downloads":
                target_location = os.path.expanduser("~/Downloads")
            elif location.lower() == "music":
                target_location = os.path.expanduser("~/Music")
            elif location.lower() == "pictures":
                target_location = os.path.expanduser("~/Pictures")
            
            # Create the full path to the new folder
            new_folder_path = os.path.join(target_location, folder_name)
            
            # Create the folder if it doesn't exist
            if not os.path.exists(new_folder_path):
                os.makedirs(new_folder_path)
                self.speech_engine.speak(f"Created folder {folder_name} on {location}")
                print(f"Created folder: {new_folder_path}")
            else:
                self.speech_engine.speak(f"Folder {folder_name} already exists on {location}")
                print(f"Folder already exists: {new_folder_path}")
                
        except Exception as e:
            print(f"Error creating folder: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to create the folder")
    
    def rename_file(self, file_path=None, new_name=None):
        """Rename a file or folder
        
        Args:
            file_path (str, optional): Path to the file/folder to rename
            new_name (str, optional): New name for the file/folder
        """
        try:
            # Check if we're in test mode
            if hasattr(self.speech_engine, 'test_command'):
                test_file = file_path or "test_file.txt"
                test_new_name = new_name or "renamed_file.txt"
                self.speech_engine.speak(f"Renaming {test_file} to {test_new_name} (TEST MODE)")
                print(f"[TEST MODE] Would rename: {test_file} to {test_new_name}")
                return
                
            # Interactive mode to get file path if not provided
            if not file_path:
                self.speech_engine.speak("What file do you want to rename? Please provide the full path.")
                file_path = self.speech_engine.take_command()
                if not file_path or file_path.lower() == "none":
                    self.speech_engine.speak("I couldn't understand the file path. Please try again.")
                    return
                    
            # Expand user directory if needed (like ~/Documents)
            if file_path.startswith("~"):
                file_path = os.path.expanduser(file_path)
                
            # Check if file exists
            if not os.path.exists(file_path):
                self.speech_engine.speak("I couldn't find that file. Please check the path and try again.")
                print(f"File not found: {file_path}")
                return
                
            # Get new name if not provided
            if not new_name:
                self.speech_engine.speak("What should the new name be?")
                new_name = self.speech_engine.take_command()
                if not new_name or new_name.lower() == "none":
                    self.speech_engine.speak("I couldn't understand the new name. Please try again.")
                    return
            
            # Get the directory and create the new path
            directory = os.path.dirname(file_path)
            new_path = os.path.join(directory, new_name)
            
            # Perform the rename
            os.rename(file_path, new_path)
            self.speech_engine.speak(f"Renamed file to {new_name}")
            print(f"Renamed: {file_path} -> {new_path}")
            
        except Exception as e:
            print(f"Error renaming file: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to rename the file")
    
    def save_text_to_file(self, text=None, file_name=None, location="desktop"):
        """Save text to a file
        
        Args:
            text (str, optional): Text to save
            file_name (str, optional): Name of the file
            location (str, optional): Where to save the file ('desktop', 'documents', etc.)
        """
        try:
            # Check if we're in test mode
            if hasattr(self.speech_engine, 'test_command'):
                test_text = text or "This is test content"
                test_file = file_name or "note.txt"
                test_location = self.desktop_dir if location == "desktop" else os.path.expanduser("~")
                self.speech_engine.speak(f"Saving text to {test_file} on {location} (TEST MODE)")
                print(f"[TEST MODE] Would save text to: {os.path.join(test_location, test_file)}")
                return
            
            # Get text content if not provided
            if not text:
                self.speech_engine.speak("What text would you like to save?")
                text = self.speech_engine.take_command()
                if not text or text.lower() == "none":
                    self.speech_engine.speak("I couldn't understand what to save. Please try again.")
                    return
            
            # Get file name if not provided
            if not file_name:
                timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                file_name = f"note_{timestamp}.txt"
                self.speech_engine.speak(f"Saving as {file_name}")
            
            # Determine the target location
            target_location = self.desktop_dir  # Default to desktop
            if location.lower() == "documents":
                target_location = os.path.expanduser("~/Documents")
            elif location.lower() == "downloads":
                target_location = os.path.expanduser("~/Downloads")
            
            # Create the full file path
            file_path = os.path.join(target_location, file_name)
            
            # Write the text to the file
            with open(file_path, 'w') as f:
                f.write(text)
                
            self.speech_engine.speak(f"Saved text to {file_name} on {location}")
            print(f"Saved text to: {file_path}")
            
        except Exception as e:
            print(f"Error saving text: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to save the text")
            try:
                webbrowser.open("https://music.youtube.com")
            except Exception as e:
                print(f"Error opening YouTube Music: {str(e)}")
                self.speech_engine.speak("I encountered an error while trying to open YouTube Music")

# ===============================
# Smart Search Module
# ===============================

class SmartSearch:
    """Advanced search capabilities with natural language processing"""
    
    def __init__(self, speech_engine, web_automation):
        """Initialize with speech engine and web automation for feedback and actions"""
        self.speech_engine = speech_engine
        self.web_automation = web_automation
        
        # Search engine preferences
        self.search_engines = {
            "google": "https://www.google.com/search?q=",
            "bing": "https://www.bing.com/search?q=",
            "duckduckgo": "https://duckduckgo.com/?q=",
            "yahoo": "https://search.yahoo.com/search?p=",
        }
        
        # Default search engine
        self.default_engine = "google"
        
    def detect_intent(self, query):
        """Analyze the query to detect search intent
        
        Args:
            query (str): The user's search query
            
        Returns:
            tuple: (intent_type, params) where intent_type is a string like 'web', 'image', 'video'
                  and params contains additional parameters for the search
        """
        query = query.lower()
        
        # Check for image search intent
        if any(phrase in query for phrase in ["show me images of", "show images of", "pictures of", "images of"]):
            for phrase in ["show me images of", "show images of", "pictures of", "images of"]:
                if phrase in query:
                    search_term = query.split(phrase)[1].strip()
                    return "image", {"term": search_term}
            
        # Check for video search intent
        if any(phrase in query for phrase in ["show me videos of", "videos of", "video about"]):
            for phrase in ["show me videos of", "videos of", "video about"]:
                if phrase in query:
                    search_term = query.split(phrase)[1].strip()
                    return "video", {"term": search_term}
                    
        # Check for map/location search intent
        if any(phrase in query for phrase in ["where is", "location of", "directions to", "map of"]):
            for phrase in ["where is", "location of", "directions to", "map of"]:
                if phrase in query:
                    location = query.split(phrase)[1].strip()
                    return "map", {"location": location}
        
        # Check for explicit search engine preference
        for engine in self.search_engines.keys():
            if query.startswith(f"search {engine} for") or query.startswith(f"search on {engine} for"):
                search_term = query.split("for")[1].strip()
                return "web", {"term": search_term, "engine": engine}
                
        # Check for shopping intent
        if any(phrase in query for phrase in ["shop for", "buy", "purchase", "find products"]):
            for phrase in ["shop for", "buy", "purchase", "find products"]:
                if phrase in query:
                    product = query.split(phrase)[1].strip()
                    return "shopping", {"product": product}
        
        # Default to web search for the entire query
        return "web", {"term": query, "engine": self.default_engine}
    
    def execute_search(self, query):
        """Execute a smart search based on the query
        
        Args:
            query (str): The user's search query
        """
        intent, params = self.detect_intent(query)
        
        if intent == "web":
            self.speech_engine.speak(f"Searching {params.get('engine', self.default_engine)} for {params['term']}")
            engine_url = self.search_engines.get(params.get('engine', self.default_engine))
            search_url = f"{engine_url}{params['term'].replace(' ', '+')}"
            webbrowser.open(search_url)
            
        elif intent == "image":
            self.speech_engine.speak(f"Searching for images of {params['term']}")
            search_url = f"https://www.google.com/search?q={params['term'].replace(' ', '+')}&tbm=isch"
            webbrowser.open(search_url)
            
        elif intent == "video":
            self.speech_engine.speak(f"Searching for videos of {params['term']}")
            search_url = f"https://www.youtube.com/results?search_query={params['term'].replace(' ', '+')}"
            webbrowser.open(search_url)
            
        elif intent == "map":
            self.speech_engine.speak(f"Showing map for {params['location']}")
            search_url = f"https://www.google.com/maps/search/{params['location'].replace(' ', '+')}"
            webbrowser.open(search_url)
            
        elif intent == "shopping":
            self.speech_engine.speak(f"Searching for {params['product']} to buy")
            search_url = f"https://www.google.com/search?q={params['product'].replace(' ', '+')}&tbm=shop"
            webbrowser.open(search_url)
    
    def set_default_search_engine(self, engine):
        """Set the default search engine
        
        Args:
            engine (str): The name of the search engine to set as default
        """
        if engine.lower() in self.search_engines:
            self.default_engine = engine.lower()
            self.speech_engine.speak(f"Default search engine set to {engine}")
            return True
        else:
            self.speech_engine.speak(f"Sorry, {engine} is not supported. Available engines are: {', '.join(self.search_engines.keys())}")
            return False
            
    def contextual_search(self, query, context=None):
        """Perform a search taking into account previous context
        
        Args:
            query (str): The user's search query
            context (dict, optional): Previous search context
        """
        # If there's context, try to augment the query
        if context and 'previous_query' in context:
            # Handle follow-up questions
            if query.startswith(('what about', 'how about', 'what is', 'tell me about')):
                # Extract the subject of the follow-up
                subject = ""
                for phrase in ['what about', 'how about', 'what is', 'tell me about']:
                    if query.startswith(phrase):
                        subject = query[len(phrase):].strip()
                        break
                
                # Only proceed if we extracted a subject
                if subject:
                    # Combine with previous context
                    previous_subject = context.get('subject', context.get('previous_query'))
                    augmented_query = f"{subject} related to {previous_subject}"
                    
                    self.speech_engine.speak(f"Searching for {augmented_query}")
                    self.execute_search(augmented_query)
                    
                    return {'previous_query': query, 'subject': subject, 'context': previous_subject}
        
        # No context or not a follow-up, execute normal search
        self.execute_search(query)
        
        # Return new context
        return {'previous_query': query}

# ===============================
# Information Module
# ===============================

class InformationModule:
    """Handles information retrieval operations"""
    
    def __init__(self, speech_engine):
        """Initialize with speech engine for feedback"""
        self.speech_engine = speech_engine
        
        # Dictionary of people information
        self.people_info = {
            "sahil": {
                "full_name": "Sahil Shaikh",
                "description": "He is one of the programmers who developed me. He is a student of computer science in third year."
            },
            "rushikesh": {
                "full_name": "Rushikesh Lambud",
                "description": "He is a member of the group who studied voice assistants. He is also studying computer science in third year."
            },
            "shrawani": {
                "full_name": "Shrawani Birajdar",
                "description": "She is a member of the group who studied voice assistants. She is also studying computer science in third year."
            },
            "meera": {
                "full_name": "Meera Jadhav",
                "description": "She is a member of the group who studied voice assistants. She is also studying computer science in third year."
            }
        }
    
    def search_wikipedia(self, query):
        """Search Wikipedia for information"""
        if not query:
            self.speech_engine.speak("Please specify what you want to search for on Wikipedia.")
            return
            
        self.speech_engine.speak(f"Searching Wikipedia for {query}")
        try:
            results = wikipedia.summary(query, sentences=2)
            self.speech_engine.speak("According to Wikipedia")
            self.speech_engine.speak(results)
            print(f"Wikipedia results: {results}")
        except Exception as e:
            print(f"Error searching Wikipedia: {str(e)}")
            self.speech_engine.speak(f"Sorry, I couldn't find information about {query} on Wikipedia.")
    
    def get_latest_news(self, category="general"):
        """Get the latest news headlines"""
        self.speech_engine.speak(f"Fetching the latest {category} news headlines")
        
        try:
            # Use News API or similar service in a real implementation
            # Here we're using a direct request to a news site
            headers = {'User-Agent': 'Mozilla/5.0'}
            if category.lower() == "technology":
                url = "https://news.google.com/rss/search?q=technology"
            elif category.lower() == "sports":
                url = "https://news.google.com/rss/search?q=sports"
            elif category.lower() == "business":
                url = "https://news.google.com/rss/search?q=business"
            elif category.lower() == "health":
                url = "https://news.google.com/rss/search?q=health"
            else:
                url = "https://news.google.com/rss"
                
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, 'xml')
                headlines = []
                
                # Get the first 5 headlines
                items = soup.find_all('item', limit=5)
                for item in items:
                    headlines.append(item.title.text)
                
                self.speech_engine.speak("Here are the latest headlines:")
                for i, headline in enumerate(headlines, 1):
                    self.speech_engine.speak(f"{i}. {headline}")
                    print(f"{i}. {headline}")
            else:
                self.speech_engine.speak("I couldn't retrieve the news headlines at this time.")
                print(f"Error retrieving news: Status code {response.status_code}")
                
        except Exception as e:
            print(f"Error retrieving news: {str(e)}")
            self.speech_engine.speak("I encountered an error while trying to get the latest news")
            
            # Fallback to opening a news website
            self.speech_engine.speak("Opening a news website instead")
            webbrowser.open("https://news.google.com")
    
    def provide_weather(self, city):
        """Provide weather information for a city using OpenWeatherMap API"""
        try:
            self.speech_engine.speak(f"Getting weather information for {city}...")
            
            # Check if API key is available in an environment variable or configuration
            api_key = os.environ.get('OPENWEATHER_API_KEY', '')
            
            if not api_key:
                # For Replit simulation, provide a simulated response
                print(f"[SIMULATION] Getting weather data for: {city}")
                self.speech_engine.speak(f"The weather in {city} is currently 72°F with clear skies.")
                print(f"Note: For real weather data, add an OpenWeatherMap API key to the environment variables.")
                return
                
            # Build API URL
            base_url = "http://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': city,
                'appid': api_key,
                'units': 'imperial'  # For temperature in Fahrenheit
            }
            
            # Make API request
            response = requests.get(base_url, params=params)
            
            if response.status_code == 200:
                # Parse weather data
                weather_data = response.json()
                temp = weather_data['main']['temp']
                feels_like = weather_data['main']['feels_like']
                humidity = weather_data['main']['humidity']
                description = weather_data['weather'][0]['description']
                wind_speed = weather_data['wind']['speed']
                
                # Format response
                weather_info = (
                    f"The current weather in {city} is {description} with a temperature of {temp}°F. "
                    f"It feels like {feels_like}°F. "
                    f"The humidity is {humidity}% and wind speed is {wind_speed} miles per hour."
                )
                
                # Speak and print weather information
                self.speech_engine.speak(weather_info)
                print(f"Weather in {city}: {temp}°F, {description}, Humidity: {humidity}%, Wind: {wind_speed} mph")
                
            elif response.status_code == 401:
                self.speech_engine.speak("Sorry, the weather API key is invalid.")
                print("Invalid API key. Please check your OpenWeatherMap API key.")
            elif response.status_code == 404:
                self.speech_engine.speak(f"Sorry, I couldn't find weather data for {city}.")
                print(f"City not found: {city}")
            else:
                self.speech_engine.speak("I encountered an issue retrieving weather information.")
                print(f"Error: Status code {response.status_code}")
                
        except Exception as e:
            print(f"Error getting weather: {str(e)}")
            self.speech_engine.speak("I encountered an error while retrieving weather information.")
    
    def provide_person_info(self, person_name):
        """Provide information about a person from our predefined database"""
        person_name = person_name.lower()
        
        if person_name in self.people_info:
            person = self.people_info[person_name]
            self.speech_engine.speak(f"{person['full_name']}. {person['description']}")
        else:
            self.speech_engine.speak(f"I don't have information about {person_name}.")

# ===============================
# Command Processor
# ===============================

class CommandProcessor:
    """Processes and routes user commands to appropriate modules"""
    
    def __init__(self, speech_engine, web_automation, system_controls, information, smart_search=None, document_handler=None, gmail_handler=None):
        """Initialize with all required modules"""
        self.speech_engine = speech_engine
        self.web_automation = web_automation
        self.system_controls = system_controls
        self.information = information
        self.smart_search = smart_search
        self.document_handler = document_handler
        self.gmail_handler = gmail_handler
        
        # Initialize search context for contextual searches
        self.search_context = None
        
        # Language settings
        self.current_language = 'en-US'
        self.supported_languages = {
            'english': 'en-US',
            'spanish': 'es-ES',
            'french': 'fr-FR',
            'german': 'de-DE',
            'italian': 'it-IT',
            'japanese': 'ja-JP',
            'korean': 'ko-KR',
            'portuguese': 'pt-BR',
            'russian': 'ru-RU',
            'chinese': 'zh-CN',
            'hindi': 'hi-IN',
            'arabic': 'ar-SA'
        }
        
    def process_command(self, command):
        """Process the voice command and route to appropriate handler
        
        Returns:
            bool: True if program should exit, False otherwise
        """
        command = command.lower()
        
        # Exit commands
        if "exit" in command or "quit" in command or "goodbye" in command or "stop" in command or "stop the application" in command or "stop application" in command:
            self.speech_engine.speak("Stopping the application. Goodbye!")
            return True
            
        # Greeting and conversation commands
        if any(word in command for word in ["hello", "hi", "hey"]):
            self.speech_engine.speak("Hello ! I am Jax, Your personal voice assistant. How may I help you?")
            return False
            
        if "how are you" in command:
            self.speech_engine.speak("I'm doing well, thank you for asking. How can I assist you today?")
            return False
            
        if "wait" in command:
            self.speech_engine.speak("Ok sir, I am waiting.")
            return False
            
        if "listen" in command:
            self.speech_engine.speak("Yes, I am listening.")
            return False
            
        # Information about Jarvis
        if "your name" in command:
            self.speech_engine.speak("My name is Jax. I am your personal voice assistant.")
            return False
            
        if "who made you" in command or "who created you" in command:
            self.speech_engine.speak("I was created by a team of developers for this project.")
            return False
            
        # Time and date commands
        if "time" in command:
            current_time = datetime.datetime.now().strftime("%H:%M")
            self.speech_engine.speak(f"The current time is {current_time}")
            return False
            
        if "date" in command:
            current_date = datetime.datetime.now().strftime("%B %d, %Y")
            self.speech_engine.speak(f"Today's date is {current_date}")
            return False
            
        # Information about people
        if "who is sahil" in command:
            self.information.provide_person_info("sahil")
            return False
            
        if "who is rushikesh" in command:
            self.information.provide_person_info("rushikesh")
            return False
            
        if "who is shrawani" in command:
            self.information.provide_person_info("shrawani")
            return False
            
        if "who is meera" in command:
            self.information.provide_person_info("meera")
            return False
            
        # Web search and information retrieval
        if "wikipedia" in command:
            query = command.replace("wikipedia", "").strip()
            self.information.search_wikipedia(query)
            return False
            
        if "youtube" in command:
            if "search" in command:
                query = command.replace("youtube", "").replace("search", "").strip()
                self.web_automation.search_youtube(query)
            elif "close" in command:
                self.web_automation.close_youtube()
            else:
                self.web_automation.open_youtube()
            return False
            
        if "google" in command:
            if command == "google":
                self.web_automation.open_google()
            else:
                query = command.replace("google", "").strip()
                self.web_automation.search_google(query)
            return False
            
        # Open websites
        if "open python" in command or "python website" in command:
            self.web_automation.open_website("python.org")
            return False
            
        # Gmail commands
        if "open gmail" in command:
            self.web_automation.open_gmail()
            return False
            
        if "read mail" in command or "read email" in command or "check mail" in command or "read my email" in command:
            if self.gmail_handler:
                # Extract parameters from command
                max_results = 5  # Default to 5 emails
                query = ""       # Default to no filter
                
                # Try to extract count
                if "last" in command or "recent" in command:
                    words = command.split()
                    for i, word in enumerate(words):
                        if word in ["last", "recent", "latest"] and i < len(words) - 1:
                            if words[i+1].isdigit():
                                max_results = int(words[i+1])
                
                # Try to extract query filters
                if "unread" in command:
                    query = "is:unread"
                elif "important" in command:
                    query = "is:important"
                
                # Read emails and report results
                emails = self.gmail_handler.read_emails(max_results, query)
                
                if emails:
                    self.speech_engine.speak(f"Here are your {len(emails)} recent emails:")
                    for i, email in enumerate(emails, 1):
                        sender = email['sender'].split('<')[0].strip()  # Extract just the name part
                        self.speech_engine.speak(f"Email {i}: From {sender}, Subject: {email['subject']}")
                        print(f"From: {email['sender']}")
                        print(f"Subject: {email['subject']}")
                        print(f"Preview: {email['snippet']}")
                        print("-" * 50)
                        
                        # Pause between emails for better listening experience
                        if i < len(emails):
                            time.sleep(1)
            else:
                self.speech_engine.speak("Gmail handler is not available. Please set up the Gmail API integration first.")
            return False
            
        if "compose email" in command or "write email" in command or "new email" in command or "send email" in command or "type message" in command:
            if self.gmail_handler:
                # Start email composition process
                recipient, subject, body = self.gmail_handler.compose_email()
                
                if recipient and subject and body:
                    # Ask for confirmation
                    self.speech_engine.speak("Do you want to send this email? Say yes or no.")
                    print("Do you want to send this email? (yes/no)")
                    confirmation = input("Your response: ").strip().lower()
                    
                    if confirmation in ["yes", "y", "sure", "ok", "send it"]:
                        # Send the email
                        if self.gmail_handler.send_email(recipient, subject, body):
                            self.speech_engine.speak("Email sent successfully!")
                        else:
                            self.speech_engine.speak("There was a problem sending your email. Please try again.")
                    else:
                        self.speech_engine.speak("Email sending cancelled.")
                else:
                    self.speech_engine.speak("Email composition was cancelled.")
            else:
                self.speech_engine.speak("Gmail handler is not available. Please set up the Gmail API integration first.")
            return False
            
        if "send mail" in command or "send the email" in command:
            if self.gmail_handler:
                # Extract parameters from command if provided
                to = None
                subject = None
                body = None
                
                # Handle simple direct commands with pre-set values
                if "send mail to" in command:
                    # Extract recipient
                    to_part = command.split("send mail to", 1)[1].strip()
                    if to_part:
                        to = to_part
                        
                        # Ask for remaining details
                        self.speech_engine.speak(f"What should be the subject of the email to {to}?")
                        subject = input("Enter subject: ").strip()
                        
                        self.speech_engine.speak("What message would you like to send?")
                        body = input("Enter message body: ").strip()
                        
                        # Send the email
                        if to and subject and body:
                            if self.gmail_handler.send_email(to, subject, body):
                                self.speech_engine.speak("Email sent successfully!")
                            else:
                                self.speech_engine.speak("There was a problem sending your email. Please try again.")
                        else:
                            self.speech_engine.speak("Missing information for sending email.")
                else:
                    # If no parameters in command, start the composition process
                    recipient, subject, body = self.gmail_handler.compose_email()
                    
                    if recipient and subject and body:
                        # Send the email
                        if self.gmail_handler.send_email(recipient, subject, body):
                            self.speech_engine.speak("Email sent successfully!")
                        else:
                            self.speech_engine.speak("There was a problem sending your email. Please try again.")
                    else:
                        self.speech_engine.speak("Email sending cancelled.")
            else:
                self.speech_engine.speak("Gmail handler is not available. Please set up the Gmail API integration first.")
            return False
            
        if "open drive" in command:
            self.web_automation.open_website("drive.google.com/drive/my-drive")
            return False
            
        if "open instagram" in command:
            self.web_automation.open_website("instagram.com/accounts/login")
            return False
            
        if "open facebook" in command:
            self.web_automation.open_website("facebook.com")
            return False
            
        if "open whatsapp" in command:
            self.web_automation.open_website("web.whatsapp.com")
            return False
            
        if "open telegram" in command:
            self.web_automation.open_website("web.telegram.org")
            return False
            
        if "open map" in command:
            self.web_automation.open_website("google.com/maps")
            return False
            
        if "website" in command:
            site = command.replace("website", "").replace("open", "").strip()
            self.web_automation.open_website(site)
            return False
            
        # Media playback
        if "play music" in command or "music" in command:
            self.system_controls.play_music()
            return False
            
        # Application control
        if "open" in command:
            for app in APPLICATIONS:
                if app["keyword"] in command:
                    self.system_controls.open_application(app["name"], app["path"])
                    return False
                    
        if "close" in command:
            for app in APPLICATIONS:
                if app["keyword"] in command:
                    self.system_controls.close_application(app["name"], app["process"])
                    return False
                    
        # YouTube automation
        if "youtube control" in command or "control youtube" in command:
            self.web_automation.youtube_automation()
            return False
            
        # Chrome automation
        if "chrome control" in command or "control chrome" in command:
            self.web_automation.chrome_automation()
            return False
            
        # Screenshot
        if "screenshot" in command or "take screenshot" in command:
            self.system_controls.take_screenshot()
            return False
            
        # News headlines
        if "news" in command:
            category = "general"
            if "technology" in command or "tech" in command:
                category = "technology"
            elif "sports" in command or "sport" in command:
                category = "sports"
            elif "business" in command:
                category = "business"
            elif "health" in command:
                category = "health"
            
            self.information.get_latest_news(category)
            return False
            
        # System information
        if "system info" in command or "system information" in command or "computer info" in command or "device info" in command:
            self.system_controls.get_system_info()
            return False
            
        # Lock computer
        if "lock computer" in command or "lock the computer" in command or "lock screen" in command or "lock my computer" in command:
            self.system_controls.lock_computer()
            return False
            
        # Open screen
        if "open screen" in command or "wake screen" in command or "wake up screen" in command or "unlock screen" in command:
            self.system_controls.open_screen()
            return False
            
        # Open notepad
        if "open notepad" in command or "launch notepad" in command or "start notepad" in command:
            self.system_controls.open_notepad()
            return False
            
        # Weather information
        if "weather" in command:
            # Extract city name from command
            city = "New York"  # Default city
            if "in" in command:
                # Try to extract city after "in"
                city_part = command.split("in", 1)[1].strip()
                if city_part:
                    city = city_part
            elif "for" in command:
                # Try to extract city after "for"
                city_part = command.split("for", 1)[1].strip()
                if city_part:
                    city = city_part
            
            self.information.provide_weather(city)
            return False
            
        # Mouse position information
        if "mouse position" in command or "cursor position" in command:
            self.system_controls.get_mouse_position()
            return False
            
        # Move mouse to specific position
        if "move mouse" in command or "move cursor" in command:
            # Try to extract coordinates from command
            try:
                # Default coordinates if parsing fails
                x, y = 500, 500
                
                # Try different formats for extracting coordinates
                if "to" in command:
                    # Format: "move mouse to 100 200" or "move cursor to x 100 y 200"
                    pos_part = command.split("to", 1)[1].strip()
                    
                    # Check if format is "x 100 y 200"
                    if "x" in pos_part and "y" in pos_part:
                        x_part = pos_part.split("y")[0].strip()
                        if "x" in x_part:
                            x = int(x_part.split("x")[1].strip())
                        y_part = pos_part.split("y")[1].strip()
                        y = int(y_part.split()[0]) if y_part.split() else y
                    else:
                        # Simple format: just two numbers
                        parts = pos_part.split()
                        if len(parts) >= 2:
                            x = int(parts[0])
                            y = int(parts[1])
                
                self.system_controls.move_mouse(x, y)
            except Exception as e:
                print(f"Error parsing mouse coordinates: {str(e)}")
                self.speech_engine.speak("I couldn't understand the coordinates. Please try again with numbers.")
            return False
            
        # Mouse click commands
        if "click" in command:
            button = "left"  # Default to left click
            clicks = 1       # Default to single click
            
            if "right" in command:
                button = "right"
            elif "middle" in command:
                button = "middle"
                
            if "double" in command:
                clicks = 2
            elif "triple" in command:
                clicks = 3
                
            self.system_controls.mouse_click(button, clicks)
            return False
            
        # Mouse scroll commands
        if "scroll" in command:
            direction = "down"  # Default scroll direction
            amount = 3          # Default scroll amount
            
            if "up" in command:
                direction = "up"
            
            # Try to extract scroll amount if specified
            try:
                words = command.split()
                for i, word in enumerate(words):
                    if word.isdigit() and i > 0:
                        amount = int(word)
                        break
            except:
                # Use default amount if parsing fails
                pass
                
            self.system_controls.mouse_scroll(direction, amount)
            return False
            
        # Create folder command
        if "create folder" in command or "new folder" in command or "make folder" in command or "make directory" in command:
            # Parse location if specified
            location = "desktop"  # Default location
            if "in documents" in command or "in document" in command:
                location = "documents"
            elif "in downloads" in command:
                location = "downloads"
            elif "in music" in command:
                location = "music"
            elif "in pictures" in command:
                location = "pictures"
                
            # Try to extract folder name if specified in the command
            folder_name = None
            try:
                # Check for "called" or "named" patterns
                if "called" in command:
                    folder_name = command.split("called", 1)[1].strip()
                elif "named" in command:
                    folder_name = command.split("named", 1)[1].strip()
                # Remove any location specification from the folder name
                if folder_name and "in " in folder_name:
                    folder_name = folder_name.split("in ", 1)[0].strip()
            except:
                folder_name = None
                
            self.system_controls.create_folder(folder_name, location)
            return False
            
        # Rename file command
        if "rename file" in command or "rename folder" in command:
            file_path = None
            new_name = None
            
            # Try to extract file path and new name if specified in command
            try:
                if "from" in command and "to" in command:
                    parts = command.split("from", 1)[1].strip()
                    file_path = parts.split("to", 1)[0].strip()
                    new_name = parts.split("to", 1)[1].strip()
            except:
                # Will use interactive mode to get these parameters
                pass
                
            self.system_controls.rename_file(file_path, new_name)
            return False
            
        # Save text to file command
        if "save text" in command or "save note" in command or "create note" in command or "write note" in command:
            text = None
            file_name = None
            location = "desktop"
            
            # Parse location if specified
            if "in documents" in command or "to documents" in command:
                location = "documents"
            elif "in downloads" in command or "to downloads" in command:
                location = "downloads"
                
            # Try to extract file name if specified
            try:
                if "as" in command:
                    file_name = command.split("as", 1)[1].strip()
                    # Remove any location specification
                    if "in " in file_name:
                        file_name = file_name.split("in ", 1)[0].strip()
                    elif "to " in file_name:
                        file_name = file_name.split("to ", 1)[0].strip()
            except:
                file_name = None
                
            # Try to extract text if already specified in command
            # Usually we'll get this interactively though
            try:
                if "text" in command and ":" in command:
                    text = command.split(":", 1)[1].strip()
            except:
                text = None
                
            self.system_controls.save_text_to_file(text, file_name, location)
            return False
            
        # Smart search commands
        if self.smart_search and ("smart search" in command or "search for" in command):
            # Extract the search query
            search_query = ""
            if "smart search" in command:
                search_query = command.replace("smart search", "").strip()
            elif "search for" in command:
                search_query = command.replace("search for", "").strip()
                
            if search_query:
                # Use contextual search for maintaining conversation context
                self.search_context = self.smart_search.contextual_search(search_query, self.search_context)
            else:
                self.speech_engine.speak("What would you like to search for?")
            return False
            
        # Check email (handled above with Gmail commands)
        if "check email" in command or "check gmail" in command:
            if self.gmail_handler:
                # Read emails and report results
                emails = self.gmail_handler.read_emails(5)  # Default to 5 emails
                
                if emails:
                    self.speech_engine.speak(f"Here are your {len(emails)} recent emails:")
                    for i, email in enumerate(emails, 1):
                        sender = email['sender'].split('<')[0].strip()  # Extract just the name part
                        self.speech_engine.speak(f"Email {i}: From {sender}, Subject: {email['subject']}")
                        print(f"From: {email['sender']}")
                        print(f"Subject: {email['subject']}")
                        print(f"Preview: {email['snippet']}")
                        print("-" * 50)
                        
                        # Pause between emails for better listening experience
                        if i < len(emails):
                            time.sleep(1)
            else:
                # Fallback to web interface
                self.web_automation.open_gmail()
            return False
            
        # Open Google Drive
        if "open drive" in command or "open google drive" in command:
            self.web_automation.open_google_drive()
            return False
            
        # Open Google Calendar
        if "open calendar" in command or "check calendar" in command or "show calendar" in command:
            self.web_automation.open_calendar()
            return False
            
        # Open Settings
        if "open settings" in command or "settings" in command:
            setting_type = None
            
            # Try to extract the specific setting type
            if "wifi" in command or "network" in command:
                setting_type = "wifi"
            elif "bluetooth" in command:
                setting_type = "bluetooth"
            elif "display" in command or "screen" in command:
                setting_type = "display"
            elif "sound" in command or "audio" in command:
                setting_type = "sound"
            elif "privacy" in command:
                setting_type = "privacy"
                
            self.web_automation.open_settings(setting_type)
            return False
            
        # Document handling commands
        if self.document_handler:
            # Microsoft Word commands
            if "open word" in command:
                document_name = None
                if "document" in command:
                    document_name = self.document_handler._extract_document_name(command)
                self.document_handler.open_word(document_name)
                return False
                
            # PowerPoint commands
            if "open powerpoint" in command:
                presentation_name = None
                if "presentation" in command:
                    presentation_name = self.document_handler._extract_document_name(command)
                self.document_handler.open_powerpoint(presentation_name)
                return False
                
            # Excel commands
            if "open excel" in command:
                workbook_name = None
                if "workbook" in command or "spreadsheet" in command:
                    workbook_name = self.document_handler._extract_document_name(command)
                self.document_handler.open_excel(workbook_name)
                return False
                
            # General document operations
            if "close document" in command or "close file" in command:
                self.document_handler.close_document()
                return False
                
            if "save document" in command or "save file" in command:
                file_name = None
                if "as" in command:
                    file_name = command.split("as", 1)[1].strip()
                self.document_handler.save_document(file_name)
                return False
                
            # PowerPoint slide navigation
            if "next slide" in command:
                self.document_handler.navigate_slides("next")
                return False
                
            if "previous slide" in command:
                self.document_handler.navigate_slides("previous")
                return False
                
            if "first slide" in command:
                self.document_handler.navigate_slides("first")
                return False
                
            if "last slide" in command:
                self.document_handler.navigate_slides("last")
                return False
                
            if "start slideshow" in command or "start presentation" in command:
                self.document_handler.start_presentation()
                return False
                
            if "end slideshow" in command or "end presentation" in command or "exit slideshow" in command:
                self.document_handler.end_presentation()
                return False
                
            if "find in document" in command or "search in document" in command:
                search_term = None
                if "for" in command:
                    search_term = command.split("for", 1)[1].strip()
                if search_term:
                    self.document_handler.find_in_document(search_term)
                else:
                    self.speech_engine.speak("What should I search for in the document?")
                return False
                
            if "document info" in command or "file info" in command:
                self.document_handler.document_info()
                return False
        
        # Change language command
        if "change language" in command or "switch language" in command or "set language" in command:
            new_language = None
            
            # Try to extract the requested language
            for lang_name, lang_code in self.supported_languages.items():
                if lang_name in command:
                    new_language = lang_name
                    break
                    
            if new_language:
                # Get the language code
                lang_code = self.supported_languages.get(new_language, 'en-US')
                
                # Update the speech engine language
                self.speech_engine.language = lang_code
                self.current_language = lang_code
                
                # Confirm the language change
                self.speech_engine.speak(f"Language changed to {new_language}")
            else:
                # List available languages
                available_langs = ", ".join(list(self.supported_languages.keys()))
                self.speech_engine.speak(f"Please specify one of the supported languages: {available_langs}")
            
            return False
            
        # If no command was recognized
        self.speech_engine.speak("I'm not sure how to handle that command. Can you please try again?")
        return False

# ===============================
# Main Jarvis Assistant Class
# ===============================

class JarvisAssistant:
    """Main Jarvis Assistant class that coordinates all functionality"""
    
    def __init__(self, language='en-US'):
        """Initialize Jarvis Assistant with all necessary modules
        
        Args:
            language (str, optional): Initial language code for speech recognition and TTS
        """
        # Initialize components
        self.speech_engine = SpeechEngine(language)
        self.web_automation = WebAutomation(self.speech_engine)
        self.system_controls = SystemControls(self.speech_engine)
        self.information = InformationModule(self.speech_engine)
        
        # Initialize SmartSearch module
        self.smart_search = SmartSearch(self.speech_engine, self.web_automation)
        
        # Initialize DocumentHandler module
        self.document_handler = DocumentHandler(self.speech_engine)
        
        # Initialize GmailHandler module
        self.gmail_handler = None
        try:
            self.gmail_handler = GmailHandler(self.speech_engine)
            # Try to authenticate with Gmail
            if not self.gmail_handler.authenticate():
                print("Gmail authentication failed. Gmail functionality will be limited.")
                self.speech_engine.speak("Gmail authentication failed. I'll only be able to open Gmail in the browser.")
                self.gmail_handler = None
        except Exception as e:
            print(f"Error initializing Gmail handler: {str(e)}")
            self.speech_engine.speak("I couldn't initialize Gmail integration. I'll only be able to open Gmail in the browser.")
        
        # Initialize command processor with all modules
        self.command_processor = CommandProcessor(
            self.speech_engine,
            self.web_automation,
            self.system_controls,
            self.information,
            self.smart_search,
            self.document_handler,
            self.gmail_handler
        )
        
        # Jarvis metadata
        self.user_name = USER_NAME
        
    def wish_user(self):
        """Greet the user based on the time of day"""
        self.speech_engine.speak(f"Hello {self.user_name}, I am Jax")
        
        hour = datetime.datetime.now().hour
        if 0 <= hour < 12:
            self.speech_engine.speak("Good Morning")
        elif 12 <= hour < 18:
            self.speech_engine.speak("Good Afternoon")
        else:
            self.speech_engine.speak("Good Evening")
            
        self.speech_engine.speak("How may I help you today?")
    
    def run(self):
        """Run the main loop of Jax Assistant"""
        self.wish_user()
        
        print("\n[REPLIT ENVIRONMENT NOTICE]")
        print("This is a text-based simulation of Jarvis Voice Assistant.")
        print("In a desktop environment, Jarvis would use speech recognition and text-to-speech.")
        print("Here, you can type commands instead of speaking them.")
        print("Type 'exit', 'stop', or 'goodbye' to end the session.\n")
        
        while True:
            try:
                # Get command through text input (simulating voice input)
                command = self.speech_engine.take_command()
                
                # Process the command (returns True if should exit)
                if command and command.lower() != "none":
                    should_exit = self.command_processor.process_command(command)
                    if should_exit:
                        self.speech_engine.speak("Goodbye! Have a great day.")
                        break
                        
            except KeyboardInterrupt:
                self.speech_engine.speak("Exiting Jax. Goodbye!")
                break
                
            except Exception as e:
                print(f"Error in main loop: {str(e)}")
                self.speech_engine.speak("I encountered an error. Please try again.")

# ===============================
# Main Execution
# ===============================

if __name__ == "__main__":
    # Initialize and run Jarvis
    print("""
    ==========================================
      Voice Assistant 
    ==========================================
    """)
    
    jarvis = JarvisAssistant()
    jarvis.run()




 