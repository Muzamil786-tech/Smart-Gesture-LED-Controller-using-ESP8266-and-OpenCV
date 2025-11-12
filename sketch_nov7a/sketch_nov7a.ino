#define BLYNK_TEMPLATE_ID "TMPL3kBueYNZq"
#define BLYNK_TEMPLATE_NAME "Smart Gesture LED Controller"
#define BLYNK_AUTH_TOKEN "hzqGi2r2cosfLq-sVkZ4YBwxVXvI89iU"

#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <BlynkSimpleEsp8266.h>

//CONFIGURATION
char auth[] = BLYNK_AUTH_TOKEN;
char ssid[] = "Muzamil1";
char pass[] = "ccgz0693";

// LED pins
int leds[5] = {16, 5, 4, 14, 12};

// Blynk Virtual Pins (for LED widgets)
int vPins[5] = {V0, V1, V2, V3, V4};

ESP8266WebServer server(80);

// SETUP
void setup() {
  Serial.begin(115200);

  // Connect to Wi-Fi
  WiFi.begin(ssid, pass);
  Serial.print("Connecting to Wi-Fi");
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    Serial.print(".");
  }

  Serial.println("\n Connected to Wi-Fi!");
  Serial.print("ESP IP Address: ");
  Serial.println(WiFi.localIP());

  // Connect to Blynk Cloud
  Blynk.config(auth);
  Blynk.connect();

  // Initialize LEDs
  for (int i = 0; i < 5; i++) {
    pinMode(leds[i], OUTPUT);
    digitalWrite(leds[i], LOW);
  }

  // ---------------- HTTP ROUTES ----------------
  server.on("/", []() {
    server.send(200, "text/plain", "ESP8266 LED Finger Control (Blynk + HTTP)");
  });

  // Create routes for /ledX/on and /ledX/off
  for (int i = 0; i < 5; i++) {
    String onPath = "/led" + String(i + 1) + "/on";
    String offPath = "/led" + String(i + 1) + "/off";

    server.on(onPath.c_str(), [i]() {
      digitalWrite(leds[i], HIGH);
      Blynk.virtualWrite(vPins[i], 255);  // Update Blynk widget
      server.send(200, "text/plain", "LED " + String(i + 1) + " ON");
      Serial.println("🟢 LED " + String(i + 1) + " turned ON");
    });

    server.on(offPath.c_str(), [i]() {
      digitalWrite(leds[i], LOW);
      Blynk.virtualWrite(vPins[i], 0);
      server.send(200, "text/plain", "LED " + String(i + 1) + " OFF");
      Serial.println("🔴 LED " + String(i + 1) + " turned OFF");
    });
  }

  server.begin();
  Serial.println("🌐 HTTP server started!");
}

// ---------------- BLYNK HANDLERS ----------------
// Control from Blynk App
BLYNK_WRITE(V0) { digitalWrite(leds[0], param.asInt()); }
BLYNK_WRITE(V1) { digitalWrite(leds[1], param.asInt()); }
BLYNK_WRITE(V2) { digitalWrite(leds[2], param.asInt()); }
 BLYNK_WRITE(V3) { digitalWrite(leds[3], param.asInt()); }
BLYNK_WRITE(V4) { digitalWrite(leds[4], param.asInt()); }

// ---------------- LOOP ----------------
void loop() {
  Blynk.run();
  server.handleClient();
}
