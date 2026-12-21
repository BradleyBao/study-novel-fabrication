# DHT11 monitor

Standalone PlatformIO project for the Arduino Uno shown with the Keyestudio
Easy Module Shield V1. It reads the shield's onboard DHT11 on digital pin D4
and prints humidity and temperature to Serial every two seconds at 9600 baud.

## Setup

1. Mount the Easy Module Shield V1 onto the Arduino Uno.
2. Connect the Uno to your computer over USB.
3. Open this `DHT11Monitor/` folder in VS Code with the PlatformIO IDE
   extension.
4. Build and upload using the `uno` PlatformIO environment.
5. Open the Serial Monitor at 9600 baud to view readings.

The DHT11 is already mounted on the shield, so no separate sensor wiring is
needed. The shield's DHT11 signal is connected to D4.

## Terminal commands

Run these commands from this project directory:

```sh
pio run
pio run --target upload
pio device monitor
```

If upload port detection fails, list ports with `pio device list` and pass the
Uno's port using `--upload-port`.
