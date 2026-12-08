import threading
import unicodedata

LCD_ADDRESS = 0x3f # Check with: i2cdetect -y 1 (0x3F is also common)
I2C_PORT = 1 # The standard SDA/SCL pins
COLS = 16
SCROLL_DELAY = 0.4 # Seconds per scroll step
HOLD_STEPS = 4 # Steps to wait before scrolling starts


## Display Class ##
class Display:
	def __init__(self):
		self.lines = ("Scan an album", "")
		self.changed = threading.Event()

	# Safe to call from any thread, returns straight away
	def show(self, title, artist):
		self.lines = (clean(title), clean(artist))
		self.changed.set()

	def start(self):
		threading.Thread(target=self._run, daemon=True).start()

	# Only this thread talks to the LCD
	def _run(self):
		try:
			from RPLCD.i2c import CharLCD

			lcd = CharLCD("PCF8574", LCD_ADDRESS, port=I2C_PORT,
				cols=COLS, rows=2, auto_linebreaks=False)
			lcd.clear()
			step = 0

			while True:
				if self.changed.is_set():
					self.changed.clear()
					step = 0

				lines = self.lines
				for row, text in enumerate(lines):
					lcd.cursor_pos = (row, 0)
					lcd.write_string(window(text, step))

				# Sleep until the next scroll step, or until a new album arrives
				scrolling = any(len(text) > COLS for text in lines)
				self.changed.wait(SCROLL_DELAY if scrolling else None)
				step += 1

		# No screen shouldn't stop the rest of the app
		except Exception as e:
			print(f"[!] LCD Err: {e}")


## Helper Functions ##
# The LCD only has a basic character set, so strip accents and curly quotes
def clean(text):
	text = (text or "").replace("’", "'").replace("–", "-")
	text = unicodedata.normalize("NFKD", text)
	text = "".join(c for c in text if not unicodedata.combining(c))
	return text.encode("ascii", "replace").decode()

# The 16 characters of a line that are visible at this scroll step
def window(text, step):
	if len(text) <= COLS:
		return text.ljust(COLS)

	loop = text + "    "
	start = max(step - HOLD_STEPS, 0) % len(loop)
	return (loop + loop)[start:start + COLS]


display = Display()
