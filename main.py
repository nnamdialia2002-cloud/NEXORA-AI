from kivy.app import App
from kivy.core.window import Window
from kivy.core.clipboard import Clipboard
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.graphics import Color, RoundedRectangle

from datetime import datetime
from threading import Thread
import requests
import re


# =====================================
# API KEYS
# =====================================

TAVILY_API_KEY = ""

API_KEY = ""


# =====================================


# =====================================
# MARKDOWN CLEANER
# =====================================

def clean_text(text):

    text = re.sub(
        r'\[([^\]]+)\]\([^)]+\)',
        r'\1',
        text
    )

    text = re.sub(
        r'\*\*(.*?)\*\*',
        r'\1',
        text
    )

    text = re.sub(
        r'(?<!\*)\*([^*]+)\*(?!\*)',
        r'\1',
        text
    )

    text = re.sub(
        r'^\s*#{1,6}\s*',
        '',
        text,
        flags=re.MULTILINE
    )

    text = re.sub(
        r'^\s*[-*+]\s+',
        '',
        text,
        flags=re.MULTILINE
    )

    text = re.sub(
        r'^\s*\d+\.\s+',
        '',
        text,
        flags=re.MULTILINE
    )

    text = text.replace('**', '')
    text = text.replace('__', '')
    text = text.replace('`', '')

    return text.strip()


# =====================================
# SCREEN CONFIGURATION
# =====================================

Window.clearcolor = (0.04, 0.04, 0.08, 1)

Window.softinput_mode = "below_target"


# =====================================
# MESSAGE BUBBLE
# =====================================

class MessageBubble(BoxLayout):

    def __init__(self, sender, message, **kwargs):

        super().__init__(**kwargs)

        self.orientation = "vertical"
        self.size_hint = (1, None)

        self.padding = dp(12)
        self.spacing = dp(5)

        if sender == "YOU":

            background_color = (
                0.12, 0.30, 0.55, 1
            )

        else:

            background_color = (
                0.13, 0.14, 0.20, 1
            )

        with self.canvas.before:

            Color(*background_color)

            self.background = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(12)]
            )

        self.label = Label(
            text=message,
            color=(1, 1, 1, 1),
            font_size=dp(15),
            halign="left",
            valign="top",
            size_hint=(1, None),
            text_size=(None, None)
        )

        self.add_widget(self.label)
        self.copy_button = None

        if sender != "YOU":

            self.copy_button = Button(
                text="COPY",
                size_hint=(None, None),
                size=(dp(85), dp(32))
            )

            self.copy_button.bind(
                on_release=self.copy_message
            )

            self.add_widget(self.copy_button)

        self.bind(
            size=self.update_layout,
            pos=self.update_background
        )

        self.update_layout()
        
    def copy_message(self, instance):

        Clipboard.copy(self.label.text)

        instance.text = "COPIED!"

        Clock.schedule_once(
            lambda dt: setattr(instance, "text", "COPY"),
            2
        )

    def update_background(self, *args):
        self.background.pos = self.pos
        self.background.size = self.size

    def update_layout(self, *args):

        available_width = max(
            dp(50),
            self.width - dp(24)
        )

        self.label.text_size = (
            available_width,
            None
        )

        self.label.texture_update()

        self.label.height = (
            self.label.texture_size[1] + dp(5)
        )

        button_height = (
            dp(37) if self.copy_button else 0
        )

        self.height = (
            self.label.height
            + dp(24)
            + button_height
        )


# =====================================
# MAIN NEXORA APP
# =====================================

class NexoraApp(App):

    def build(self):

        self.title = "NEXORA AI"

        self.root_layout = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        # HEADER

        header = Label(
            text="[b]NEXORA AI[/b]\nYour Personal AI Assistant",
            markup=True,
            font_size=dp(20),
            color=(0.3, 0.75, 1, 1),
            size_hint_y=None,
            height=dp(65)
        )

        self.root_layout.add_widget(header)

        # CHAT AREA

        self.scroll = ScrollView(
            size_hint=(1, 1),
            do_scroll_x=False
        )

        self.chat_layout = BoxLayout(
            orientation="vertical",
            size_hint=(None, None),
            spacing=dp(10),
            padding=dp(5)
        )

        self.chat_layout.bind(
            minimum_height=self.chat_layout.setter(
                "height"
            )
        )

        self.chat_layout.width = self.scroll.width

        self.scroll.bind(
            width=self.update_chat_width
        )

        self.scroll.add_widget(
            self.chat_layout
        )

        self.root_layout.add_widget(
            self.scroll
        )

        # INPUT AREA

        input_layout = BoxLayout(
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        self.input_box = TextInput(
            hint_text="Ask NEXORA anything...",
            multiline=False,
            font_size=dp(16),
            background_color=(0.12, 0.13, 0.18, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(0.6, 0.6, 0.6, 1),
            cursor_color=(0.3, 0.75, 1, 1),
            padding=[dp(12), dp(15)]
        )

        self.input_box.bind(
            on_text_validate=self.send_message
        )

        send_button = Button(
            text="SEND",
            size_hint_x=None,
            width=dp(85),
            background_normal="",
            background_color=(0.1, 0.4, 0.8, 1),
            color=(1, 1, 1, 1),
            font_size=dp(14)
        )

        send_button.bind(
            on_press=self.send_message
        )

        input_layout.add_widget(
            self.input_box
        )

        input_layout.add_widget(
            send_button
        )

        self.root_layout.add_widget(
            input_layout
        )

        # WELCOME MESSAGE

        self.add_message(
            "NEXORA",
            "Hello! I am NEXORA AI.\n\n"
            "Ask me anything. I am ready to help you."
        )

        return self.root_layout

    # =================================
    # UPDATE CHAT WIDTH
    # =================================

    def update_chat_width(self, instance, width):

        self.chat_layout.width = width

        for bubble in self.chat_layout.children:

            bubble.update_layout()

    # =================================
    # DISPLAY CHAT MESSAGE
    # =================================

    def add_message(self, sender, message):

        bubble = MessageBubble(
            sender,
            message,
            size_hint_x=1
        )

        self.chat_layout.add_widget(
            bubble
        )

        Clock.schedule_once(
            lambda dt: self.scroll_to_bottom(),
            0.2
        )

        return bubble

    # =================================
    # SCROLL TO BOTTOM
    # =================================

    def scroll_to_bottom(self):

        self.scroll.scroll_y = 0

    # =================================
    # SEND MESSAGE
    # =================================

    def send_message(self, instance):

        question = self.input_box.text.strip()

        if not question:
            return

        self.input_box.text = ""

        self.add_message(
            "YOU",
            question
        )

        self.thinking_bubble = self.add_message(
            "NEXORA",
            "Thinking..."
        )

        Thread(
            target=self.get_response,
            args=(question,),
            daemon=True
        ).start()

    # =================================
    # GET AI RESPONSE
    # =================================

    def get_response(self, question):

        try:

            response = requests.post(
                "https://nexora-ai-em7g.onrender.com/chat",
                json={
                    "question": question
                },
                timeout=120
            )

            response.raise_for_status()

            data = response.json()

            answer = data.get(
                "answer",
                "NEXORA could not generate a response."
            )

        except requests.exceptions.Timeout:

            answer = (
                "NEXORA is taking too long to respond. "
                "Please try again."
            )

        except Exception as error:

            answer = (
                "Sorry, I encountered a problem.\n\n"
                + str(error)
            )

        Clock.schedule_once(
            lambda dt: self.show_response(answer)
        )
    # DISPLAY CLEAN AI ANSWER

    def show_response(self, answer):

        cleaned_answer = clean_text(answer)

        self.thinking_bubble.label.text = cleaned_answer

        self.thinking_bubble.update_layout()

        Clock.schedule_once(
            lambda dt: self.scroll_to_bottom(),
            0.2
        )


# START NEXORA AI

if __name__ == "__main__":

    NexoraApp().run()