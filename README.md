# AssistCom

## Project Overview

AssistCom is a Python desktop application that turns webcam-detected hand poses into written and spoken phrases. It is designed to help people with speech difficulties communicate everyday needs to a caregiver. The three contributors built it as a team project at the Universidade de Caxias do Sul (UCS), Brazil.

## Key Features

- **Caregiver setup.** Create a caregiver account, register one patient, and assign phrases to that patient's gestures. The patient can use the communication screen without a separate login.
- **Built-in and custom poses.** Configure an open hand, closed fist, or one, two, or three raised fingers. Record ten samples to add a custom pose, then edit or delete it from the configuration screen.
- **Text and local speech.** Display the assigned phrase in the communication window and read it aloud with the operating system's speech engine. The text stays visible if audio fails.
- **Local processing and storage.** The app processes camera frames in memory and stores profiles, gesture samples, and phrases in SQLite.

## Tech Stack

| Technology | Role |
| --- | --- |
| Python | Application logic and standard-library utilities |
| OpenCV | Webcam capture and frame preprocessing |
| MediaPipe Hand Landmarker | Detection of 21 hand landmarks |
| Tkinter and Pillow | Desktop interface and camera preview |
| SQLite | Local persistence through Python's `sqlite3` module |
| pyttsx3 | Local text-to-speech |
| pytest and pytest-bdd | Automated regression tests and behavior scenarios |

## How It Works

1. The caregiver associates a phrase with a built-in or custom pose. For example, a raised finger could mean “I need water.”
2. OpenCV reads webcam frames, and the bundled MediaPipe model locates 21 landmarks on one hand.
3. AssistCom normalizes the landmark coordinates and compares them with recorded samples. If no custom pose matches, built-in rules count raised fingers on an upright hand, excluding the thumb.
4. The communication controller looks up the patient's phrase, displays it, and requests speech playback when the gesture and phrase pair changes. Holding the same pose keeps the message on screen without repeating it on every frame.

Custom gestures represent static hand poses. The app classifies individual frames and provides feedback when a hand is missing or the frame is too dark or too bright.

## Architecture

The code follows a Model–View–Controller (MVC) structure in a single desktop application.

| Component | Responsibility |
| --- | --- |
| [`main.py`](main.py) | Initializes the database and coordinates navigation in the Tkinter window. |
| [Models](src/models) | Represent domain entities, capture landmarks, and classify built-in and custom poses. |
| [Views](src/views) | Render caregiver screens, camera previews, and communication feedback. |
| [Controllers](src/controllers) | Coordinate authentication, patient setup, gesture samples, phrase lookup, and playback requests. |
| [Persistence](src/database.py) and [password hashing](src/seguranca.py) | Manage the SQLite schema and migrations, and hash passwords with salted PBKDF2-HMAC-SHA256. |
| [Audio](src/audio.py) | Runs local speech synthesis in a child process. |

See the [architecture notes](docs/ARQUITETURA.md) and [database documentation](docs/BANCO_DADOS.md) for implementation details in Portuguese.

## Getting Started

The original project documents 64-bit Windows with Python 3.15.1 and Tkinter as its reference environment. For an end-to-end demo, use a webcam with camera permission, an audio output device, and an installed system voice. The interface is in Portuguese.

Run these commands in PowerShell from the repository root.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

The Hand Landmarker model is bundled at `src/models/hand_landmarker.task`. On a fresh database, sign in with the local demo account (`maria` / `1234`) or create a caregiver account and register a patient. Open **Gestos e frases** (Gestures and phrases), select a gesture, enter a phrase, and save it. Then select **Iniciar comunicação** (Start communication) and start the camera. See the [user guide](docs/MANUAL_USUARIO.md) for custom pose registration.

Use fictional data for demos. The app stores patient data in an unencrypted local SQLite file, `projeto.db`, which Git ignores.

## Running Tests

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q --junitxml=output/testes/junit.xml
```

The suite covers behavior scenarios, SQLite integration, and interface regressions through test adapters. It uses simulated hardware and runs without a webcam, speakers, or a graphical session. The [GitHub Actions workflow](.github/workflows/testes.yml) runs the suite on Windows. Recognition accuracy, accessibility with users, and audible speech quality require manual validation. See the [test plan](docs/TESTES.md).

## Screenshots

These screenshots come from the team's [final project presentation](docs/Apresentacao_Final_AssistCom.pdf).

| Caregiver dashboard | Gesture and phrase setup | Recognition screen |
| --- | --- | --- |
| ![Caregiver dashboard showing the communication and patient setup controls](docs/screenshots/main-menu.png) | ![Gesture and phrase setup showing a custom pose form and sample counter](docs/screenshots/gesture-configuration.png) | ![Recognition screen with camera controls and message output](docs/screenshots/gesture-recognition.png) |

## Contributors

- [Guilherme Pasquali Rech](https://github.com/guilhermeprech)
- [Guilherme Kairê Morais Barea](https://github.com/gkmbarea)
- [Guilherme Felipe Molon](https://github.com/gfmolon)

This portfolio repository preserves the commit history of the [original UCS team project](https://github.com/ADS-ProjetoTematicoII-2026-4/Grupo02). The project is distributed under the [MIT License](LICENSE).
