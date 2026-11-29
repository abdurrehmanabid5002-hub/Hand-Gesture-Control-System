# AirControl Studio

**AI-Based Real-Time Hand Gesture Control System**

AirControl Studio is a Windows-first Python desktop app that combines webcam hand tracking, a Pygame dashboard, air drawing, three gesture-driven games, slide shortcuts, configurable website launching, and opt-in mouse control. Static poses are classified from MediaPipe's 21 hand landmarks; swipe and two-hand zoom recognition use movement history. Drawing is a drawing tool. Character recognition is a separate, optional train-your-own image classifier.

## Features

- Live webcam preview and hand landmark overlay; tracking runs in a worker thread so the Pygame interface remains responsive. Startup tries OpenCV's automatic backend, DirectShow, and Media Foundation against the selected camera and indices 0–2.
- Shared rule-based recognition for index, open palm, fist, peace sign, and thumb-index pinch, plus swipe and two-hand zoom movement.
- Air Writing and Air Drawing on one canvas: adaptive fingertip smoothing, interpolated continuous strokes, four colors, eraser, brush sizing, clear, and PNG export.
- Games: Tic-Tac-Toe (minimax AI or two players), Dot Merge (clear connected same-color groups), and Connect the Dots (ordered sequence). A smoothed index-tip cursor shows the target; pinch places X/O, clears the highlighted dot group, or joins the next pattern dot.
- Presentation mode sends configurable keyboard shortcuts to the active presentation app, with cooldown and pause/resume.
- Website Launcher loads editable gesture-to-URL mappings, supports confirmation, and uses a launch cooldown.
- Air Mouse is paused on entry, requires Space to enable, smooths index fingertip movement, pinches to drag/click, uses peace for right click, and keeps PyAutoGUI's corner fail-safe enabled. Escape pauses immediately.
- JSON settings, optional character sample collection/training/prediction scripts, and unit tests for logic that can be checked without physical devices.

## Windows setup (Python 3.11.5, 64-bit)

Install Python 3.11.5 x64 and check **Add Python to PATH**. In VS Code, open this folder, install the Microsoft Python extension, then use **Python: Select Interpreter** and choose `.venv\Scripts\python.exe`.

In PowerShell, from the project folder:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

If PowerShell blocks activation, use the venv executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Allow camera access in Windows privacy settings. Use `Ctrl+Q` or the dashboard Exit button to close. `Esc` returns to the dashboard; in Air Mouse it also stops automation.

## MediaPipe model setup

This project pins **MediaPipe 0.10.21** and uses the `mediapipe.solutions.hands.Hands` API that ships with that package. The package contains its hand detector and landmark model resources, so this implementation does not need a separately downloaded `.task` or `.tflite` file. Do not swap in MediaPipe Tasks APIs without updating the camera adapter and setup instructions together.

The camera defaults to index `0`, mirrored preview, two hands, 0.60 detection confidence, and 0.55 tracking confidence. Startup tries OpenCV's automatic backend, DirectShow, and Media Foundation and checks camera indices 0–2. Select **Gesture Settings** to change camera index or mirroring; the webcam reconnects immediately. You can also edit `data/settings/settings.json` directly.

## Use the app

The dashboard has eight options. Click an option or press `1`–`8`. The active mode uses the webcam's first detected hand for its primary point control. The camera preview is mirrored to feel like a mirror; the gesture engine reads the same mirrored coordinate system.

### Gesture mapping

| Gesture | Recognition rule | Main use |
| --- | --- | --- |
| Index | Index extended; other fingers folded | Point/cursor navigation |
| Open palm | All five fingers extended | Default website mapping: Google |
| Fist | No fingers estimated extended | Default website mapping: YouTube |
| Peace | Index and middle extended, ring and pinky folded | Default website mapping: GitHub; Air Mouse right click |
| Thumb up | Thumb extended; other fingers folded | Website Launcher: LinkedIn |
| Three fingers | Index, middle, and ring extended | Website Launcher: Amazon |
| Four fingers | Four fingers extended with thumb folded | Website Launcher: Stack Overflow |
| Rock sign | Index and pinky extended | Website Launcher: Instagram |
| Shaka | Thumb and pinky extended | Website Launcher: ChatGPT |
| Pinch | Thumb-index tip distance below threshold | Draw, game selection, mouse drag/click; Website Launcher: Reddit |
| Index point | Index extended; other fingers folded | Point/cursor navigation; Website Launcher: Wikipedia |
| Swipe left/right | Palm center crosses horizontal distance threshold within a short time window | Presentation navigation |
| Two-hand zoom in/out | Distance between tracked palm centers grows/shrinks over several frames | Presentation shortcuts |

Static poses pass through a frame-window smoother. Dynamic gestures are measured separately from time history. Settings, cooldowns, and thresholds live in `config.py`; website targets and presentation key names are in `data/settings/settings.json`.

### Mode controls

- **Air Writing / Drawing:** pinch and move to draw. Hold an open palm for about 0.65 seconds to clear the canvas; release and hold again to clear another time. Adaptive smoothing reduces small fingertip jitters while keeping quick movements responsive; stroke interpolation fills gaps between camera frames. `1`–`5` select colors, `E` toggles eraser, `+`/`-` resize brush, `C` clears, and `S` saves a PNG in `output/drawings/`.
- **Air Games:** choose **Play with AI** or **Two Players** using the Tic-Tac-Toe buttons; after a win, a result popup reports the winner or draw and offers a rematch or mode change. Move your index finger to aim; the cursor highlights the cell or dot. Pinch to place the current mark, remove a connected Dot Merge group, or connect the next sequence dot. `1` Tic-Tac-Toe, `2` Dot Merge, `3` Connect the Dots, and `R` restarts the selected game.
- **Presentation Controller:** press Space to enable/pause. A detected swipe immediately sends one slide shortcut, with a cooldown to prevent duplicate changes. Two hands moving apart or closer send rate-limited zoom steps for a smoother adjustment. By default, swipe left sends Right Arrow (next slide), swipe right sends Left Arrow (previous slide), zoom apart sends Ctrl+Numpad Plus, and zoom together sends Ctrl+Numpad Minus. The target app must be active; shortcut values can be strings or PyAutoGUI key lists in settings.
- **Website Launcher:** hold one of ten mapped poses (fist, open palm, peace, index point, pinch, thumb up, three fingers, four fingers, rock sign, or shaka) until stable. With confirmation enabled, press Enter to open or Backspace to cancel. Edit the gesture map and HTTPS URLs in settings JSON.
- **Air Mouse:** press Space after entering to enable; pinch starts a held left-button drag and releasing pinch releases the button. Peace triggers right click. Press Escape to stop. The PyAutoGUI corner fail-safe is enabled.
- **Gesture Settings:** click a setting or use arrow keys / `M`; edited JSON values save immediately.

## Optional handwriting recognition

Air writing itself does not reliably decode letters. The optional image pipeline preprocesses exported drawings to centered 28×28 ink images and trains an SVM using your own labeled examples. It needs several examples per character and enough writing variation; model accuracy depends on your sample set.

1. Save drawings from Air Writing with `S`.
2. Add samples (repeat for each drawing):

   ```powershell
   python -m ml.collect_data output/drawings/drawing_20261122_120000.png --label A
   ```

3. Collect at least 10 images across at least two labels, preferably many examples for every label, then train:

   ```powershell
   python -m ml.train_model
   ```

4. Predict a saved drawing:

   ```powershell
   python -m ml.predict output/drawings/drawing_20261122_120000.png
   ```

Training samples are stored under `data/gestures/writing/<LABEL>/`; the model is saved as `ml/writing_model.joblib`.

## Project structure

```text
main.py                     Application and Pygame event/render integration
config.py                   Defaults and runtime settings paths
core/camera.py              Threaded OpenCV capture and MediaPipe inference
core/landmarks.py           Landmark geometry and finger extension rules
core/gesture_engine.py      Static/dynamic gesture recognition
core/gesture_smoother.py    Gesture and coordinate smoothing
core/settings.py            Defaults merge and JSON persistence
modes/air_writer.py         Drawing surface and PNG saving
modes/air_mouse.py          Opt-in cursor and click automation
modes/presentation.py       Keyboard shortcut dispatch and cooldown
modes/website_launcher.py   Gesture mapping, confirmation, browser launch
modes/games/                Independent game state and rules
ui/dashboard.py             Dark dashboard components
ml/                         Optional writing-image collection and classifier
tests/                      Unit tests for game, gesture, and camera-worker logic
```

## Test and troubleshoot

Run the checks from the project directory:

```powershell
python -m unittest discover -s tests -v
python -m compileall -q .
```

These checks cover pure logic and source syntax; they do not prove camera operation, gesture reliability on your webcam, browser launching, or shortcuts in PowerPoint. Those require manual checks with the target machine and applications.

- **Camera unavailable:** quit other apps using the webcam, allow camera permissions, and try camera index `1` in Gesture Settings.
- **No hand landmarks:** improve front lighting, keep the hand in frame, and avoid a cluttered background.
- **Accidental pose detection:** move farther from the camera and hold a clear pose; the recognizer smooths across consecutive frames.
- **Presentation keys do nothing:** enable the mode with Space and ensure the presentation window is focused. Adjust key names under `presentation_keys` in settings.
- **PyAutoGUI unavailable or blocked:** confirm the venv dependencies are installed and that the OS permits desktop input automation. Air Mouse remains paused if PyAutoGUI cannot load.
- **Package install failure:** verify the selected interpreter is 64-bit Python 3.11; this requirements file pins wheels tested for that runtime.

## Safety and limitations

Computer automation is limited to the active mode. Air Mouse requires an explicit Space press every time the mode is entered; Escape pauses it, and PyAutoGUI's corner fail-safe is left on. Website launch confirmation is on by default. Gesture recognition uses geometric heuristics and can vary with hand orientation, lighting, camera placement, and user anatomy; adjust confidence thresholds and test before relying on computer-control gestures.
