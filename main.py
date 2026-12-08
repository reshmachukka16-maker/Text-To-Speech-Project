
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import pyttsx3
import threading
import queue

# -------------------------------
# Global variables
# -------------------------------

task_queue = queue.Queue()
voice_ids = []
is_busy = False

# -------------------------------
# Speech engine worker
# -------------------------------

def speech_worker():

    global voice_ids

    engine = None

    try:
        # Initialize engine only once
        engine = pyttsx3.init()

        available_voices = engine.getProperty("voices")

        voice_ids = [voice.id for voice in available_voices]

        voice_names = [voice.name for voice in available_voices]

        root.after(
            0,
            lambda: load_voices(voice_names)
        )

        while True:

            task = task_queue.get()

            if task is None:
                break

            action = task[0]

            if action == "speak":

                text, rate, vol, voice_index = task[1:]

                try:

                    engine.setProperty("rate", rate)
                    engine.setProperty("volume", vol)

                    if 0 <= voice_index < len(voice_ids):
                        engine.setProperty(
                            "voice",
                            voice_ids[voice_index]
                        )

                    # Speak complete text
                    engine.say(text)
                    engine.runAndWait()

                except Exception as error:

                    root.after(
                        0,
                        lambda e=str(error):
                        messagebox.showerror(
                            "Speech Error", e
                        )
                    )

                finally:

                    root.after(
                        0,
                        speech_finished
                    )

            elif action == "save":

                text, rate, vol, voice_index, filename = task[1:]

                try:

                    engine.setProperty("rate", rate)
                    engine.setProperty("volume", vol)

                    if 0 <= voice_index < len(voice_ids):
                        engine.setProperty(
                            "voice",
                            voice_ids[voice_index]
                        )

                    engine.save_to_file(text, filename)
                    engine.runAndWait()

                    root.after(
                        0,
                        lambda: messagebox.showinfo(
                            "Success",
                            "Audio saved successfully!"
                        )
                    )

                except Exception as error:

                    root.after(
                        0,
                        lambda e=str(error):
                        messagebox.showerror(
                            "Save Error", e
                        )
                    )

                finally:

                    root.after(
                        0,
                        save_finished
                    )

    except Exception as error:

        root.after(
            0,
            lambda e=str(error):
            messagebox.showerror(
                "Engine Error", e
            )
        )

    finally:

        if engine:
            engine.stop()


# -------------------------------
# Load voices
# -------------------------------

def load_voices(names):

    voice_box["values"] = names

    if names:
        voice_box.current(0)


# -------------------------------
# Speech completed
# -------------------------------

def speech_finished():

    global is_busy

    is_busy = False

    status_label.config(
        text="Status: Ready"
    )


def save_finished():

    global is_busy

    is_busy = False

    status_label.config(
        text="Status: Ready"
    )


# -------------------------------
# Speak function
# -------------------------------

def speak():

    global is_busy

    text = text_box.get(
        "1.0",
        tk.END
    ).strip()

    if not text:

        messagebox.showwarning(
            "Warning",
            "Please enter some text."
        )

        return

    if is_busy:

        messagebox.showwarning(
            "Warning",
            "Please wait for the current task to finish."
        )

        return

    is_busy = True

    selected_voice = voice_box.current()

    task_queue.put((
        "speak",
        text,
        speed.get(),
        volume.get(),
        selected_voice
    ))

    status_label.config(
        text="Status: Speaking..."
    )


# -------------------------------
# Save audio function
# -------------------------------

def save_audio():

    global is_busy

    if is_busy:

        messagebox.showwarning(
            "Warning",
            "Please wait for the current task to finish."
        )

        return

    text = text_box.get(
        "1.0",
        tk.END
    ).strip()

    if not text:

        messagebox.showwarning(
            "Warning",
            "Please enter some text."
        )

        return

    filename = filedialog.asksaveasfilename(
        defaultextension=".wav",
        filetypes=[
            ("WAV Audio", "*.wav")
        ]
    )

    if not filename:
        return

    is_busy = True

    selected_voice = voice_box.current()

    task_queue.put((
        "save",
        text,
        speed.get(),
        volume.get(),
        selected_voice,
        filename
    ))

    status_label.config(
        text="Status: Saving audio..."
    )


# -------------------------------
# Clear function
# -------------------------------

def clear_text():

    if is_busy:

        messagebox.showwarning(
            "Warning",
            "Please wait until the current task finishes."
        )

        return

    text_box.delete(
        "1.0",
        tk.END
    )


# -------------------------------
# Main application window
# -------------------------------

root = tk.Tk()

root.title("Text To Speech Application")

root.geometry("650x620")

root.configure(
    bg="#eaf2f8"
)


# Heading

heading = tk.Label(
    root,
    text="TEXT TO SPEECH CONVERTER",
    font=("Arial", 20, "bold"),
    bg="#eaf2f8",
    fg="#154360"
)

heading.pack(pady=15)


# Text input label

tk.Label(
    root,
    text="Enter Your Text:",
    font=("Arial", 12, "bold"),
    bg="#eaf2f8"
).pack()


# Text input box

text_box = tk.Text(
    root,
    height=9,
    width=65,
    font=("Arial", 11),
    wrap=tk.WORD
)

text_box.pack(pady=10)


# Voice selection

tk.Label(
    root,
    text="Select Voice:",
    font=("Arial", 11, "bold"),
    bg="#eaf2f8"
).pack()

voice_box = ttk.Combobox(
    root,
    state="readonly",
    width=40
)

voice_box.pack(pady=5)


# Speech speed

tk.Label(
    root,
    text="Speech Speed:",
    font=("Arial", 11, "bold"),
    bg="#eaf2f8"
).pack()

speed = tk.IntVar(value=170)

tk.Scale(
    root,
    from_=100,
    to=300,
    orient=tk.HORIZONTAL,
    variable=speed,
    bg="#eaf2f8",
    length=250
).pack()


# Volume

tk.Label(
    root,
    text="Volume:",
    font=("Arial", 11, "bold"),
    bg="#eaf2f8"
).pack()

volume = tk.DoubleVar(value=1.0)

tk.Scale(
    root,
    from_=0,
    to=1,
    resolution=0.1,
    orient=tk.HORIZONTAL,
    variable=volume,
    bg="#eaf2f8",
    length=250
).pack()


# Button frame

button_frame = tk.Frame(
    root,
    bg="#eaf2f8"
)

button_frame.pack(pady=20)


# Speak button

tk.Button(
    button_frame,
    text="Speak",
    command=speak,
    bg="#28a745",
    fg="white",
    font=("Arial", 10, "bold"),
    width=15
).grid(
    row=0,
    column=0,
    padx=8,
    pady=8
)


# Save Audio button

tk.Button(
    button_frame,
    text="Save Audio",
    command=save_audio,
    bg="#007bff",
    fg="white",
    font=("Arial", 10, "bold"),
    width=15
).grid(
    row=0,
    column=1,
    padx=8,
    pady=8
)


# Clear button

tk.Button(
    button_frame,
    text="Clear",
    command=clear_text,
    bg="#6c757d",
    fg="white",
    font=("Arial", 10, "bold"),
    width=15
).grid(
    row=0,
    column=2,
    padx=8,
    pady=8
)


# Status label

status_label = tk.Label(
    root,
    text="Status: Starting...",
    font=("Arial", 11, "bold"),
    bg="#eaf2f8",
    fg="#154360"
)

status_label.pack(pady=10)


# -------------------------------
# Start speech worker
# -------------------------------

worker_thread = threading.Thread(
    target=speech_worker,
    daemon=True
)

worker_thread.start()


# -------------------------------
# Close application
# -------------------------------

def close_application():

    task_queue.put(None)

    root.destroy()


root.protocol(
    "WM_DELETE_WINDOW",
    close_application
)


# Run application

root.mainloop()
