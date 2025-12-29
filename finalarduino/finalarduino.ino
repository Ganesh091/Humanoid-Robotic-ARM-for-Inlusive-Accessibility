#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

// OLED display width and height
#define SCREEN_WIDTH 128
#define SCREEN_HEIGHT 64

// Create the OLED display object (direct initialization with I2C address)
Adafruit_SSD1306 display(SCREEN_WIDTH, SCREEN_HEIGHT, &Wire, -1);

String gesture; // Variable to store the received gesture

void setup() {
  Serial.begin(9600); // Start serial communication at 9600 baud

  // Initialize the OLED display
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) { // Provide the I2C address directly (0x3C)
    Serial.println(F("SSD1306 allocation failed"));
    while (true); // Stop here if the display initialization fails
  }

  // Display a startup message
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println(F("Waiting for gestures..."));
  display.display();
  delay(1000);
}

void loop() {
  // Check if data is available on the serial port
  if (Serial.available()) {
    gesture = Serial.readStringUntil('\n'); // Read the gesture string until newline
    gesture.trim(); // Remove any extra whitespace or newline characters
    Serial.print("Received Gesture: ");
    Serial.println(gesture);

    // Display the received gesture on the OLED
    display.clearDisplay();
    display.setCursor(0, 0);
    display.setTextSize(2); // Larger text for better visibility
    display.println("Gesture:");
    display.setTextSize(1);
    display.setCursor(0, 30);
    display.println(gesture);
    display.display(); // Update the display
  }
}
