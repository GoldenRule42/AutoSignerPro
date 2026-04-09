# AutoSigner Pro 🖊️

AutoSigner Pro is a lightweight, Python-based macro application that allows you to physically draw your signature once, save it, and automatically replay those exact mouse strokes onto any digital document, web form, or desktop application. 
Instead of relying on clunky PDF stamp tools or uploading image files to third-party servers, AutoSigner Pro keeps your signature data entirely local and executes it natively as human-like mouse movements.

## ✨ Features

* **Vector-Based Recording:** Records your exact hand movements, not just a static image.
* **Multi-Signature Support:** Save and instantly load multiple signatures (e.g., Full Name, Initials, Work, Personal) using local JSON storage.
* **Global Hotkeys:** Execute your signature (`Ctrl+Alt+S`) while hovering over a browser or document, even when the app is minimized.
* **Transparent PNG Export:** Need a static file? Instantly export your current canvas drawing as a perfectly cropped, transparent PNG.
* **The Panic Button (`Shift+Esc`):** A global hardware interrupt that instantly stops the mouse from drawing if triggered accidentally.
* **Dynamic Adjustments:** Adjust the scale (size), drawing speed, and execution countdown on the fly without reloading the app.
* **Legacy App Mode (Chaikin Curve Smoothing):** Modern web browsers automatically smooth jagged mouse inputs. Older desktop apps (like MS Paint or older PDF readers) do not. "Legacy App Mode" runs your signature through Chaikin's Corner-Cutting Algorithm and syncs the output to a 3ms OS hardware delay to guarantee perfectly smooth, human-like curves in any software.

---

## 🛠️ Prerequisites
You will need **Python 3.x** installed on your system. 
AutoSigner Pro relies on a few external libraries. You can install them via your command prompt or terminal:

`pip install pyautogui pynput pillow`

---

## 🚀 Installation
1. Clone this repository to your local machine:
   `git clone https://github.com/YourUsername/AutoSignerPro.git`
2. Navigate to the directory:
   `cd AutoSignerPro`

---

## 📖 How to Use
1. **Launch the App:** Run the script via your terminal or by double-clicking the file:
   `python AutoSigner.py`
2. **Draw or Load:** Use your mouse or drawing tablet to sign your name in the white canvas area. Click **Save as New** to keep it for later. If you have saved signatures, click one from the left-hand list to instantly load it.
3. **Configure (Optional):**
   * Adjust the **Scale** if the target signature box is smaller/larger than your drawing.
   * Add a **Countdown** so you have time to let go of your physical mouse.
4. **Execute:** Hover your physical mouse cursor over the signature line of your document or web form. Press **`Ctrl + Alt + S`**. 
5. **Hands Off:** Let the app draw your signature! 

---

## ⚙️ Advanced Configuration
### When to use "Legacy App Mode"
* **Leave UNCHECKED:** When signing documents in modern web browsers (Chrome, Edge, Firefox), DocuSign, or modern web-based PDF editors. These platforms handle high-speed mouse inputs perfectly.
* **Leave CHECKED:** When signing inside desktop applications like MS Paint, older versions of Adobe Acrobat, or custom enterprise software. If your signature looks jagged or is drawing straight lines between points, turn this on.
### The Panic Button
Because `pyautogui` takes physical control of your cursor, it is important to know how to stop it. If you trigger a signature over the wrong window, immediately press **`Shift + Esc`**. The app checks for this keystroke between every single pixel movement and will instantly release control of your mouse.

---

## ⚠️ Disclaimer
**Local Use Only:** AutoSigner Pro saves your signature coordinate data as plain text `.json` files in the `/signatures` directory. Do not upload your personal signature `.json` files to public GitHub repositories. Keep your signature data secure on your local machine. Ensure you are authorized to use automated macro tools on the documents you are signing.
