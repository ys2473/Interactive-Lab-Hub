# Living Pagoda: An Ambient Home Awareness Lamp

**Developing and Designing Interactive Devices | Fall 2026**

## 1. Project Plan

### 1.1 Team Members and Work Distribution

- **Flora Zhang (zz979):** Raspberry Pi interaction programming, computer vision, communication between devices, and interaction optimization.
- **Yan Shen (ys2473):** Hardware configuration, exterior design, physical structure, and fabrication.

Both team members collaborated on system integration, prototype testing, final demonstration, and documentation.

### 1.2 Big Idea

Living Pagoda is an ambient home awareness lamp inspired by traditional Chinese pagodas. Each floor of the tower represents a different room in a home, such as a study, bedroom, or bathroom.

The idea originated from a personal experience: when someone is studying behind a closed door, family members may not know whether they are home or available to be interrupted.

The lamp uses different lighting patterns to communicate room occupancy and activity. Our goal is to create a subtle, non-intrusive way for family members to understand each other's presence and activity without constantly checking or interrupting them.

In our final prototype, we use two simulated rooms to demonstrate three different interaction states:

- **Standing:** The corresponding LED remains steadily illuminated.
- **Resting:** The corresponding LED produces a slow breathing effect.
- **Empty:** The corresponding LED gradually fades out.

<img width="764" height="345" alt="dengguangjiaohu" src="https://github.com/user-attachments/assets/e2e47f91-1dba-416c-9ecd-bc5679a60c5c" />

Each room is monitored independently, allowing multiple room states to be communicated simultaneously.

### 1.3 Project Timeline

| Date | Planned Tasks |
| --- | --- |
| Nov 11–15 | Finalize the concept, interaction design, hardware requirements, and initial sketches. |
| Nov 16–20 | Collect hardware components and conduct initial functional tests. |
| Nov 21–30 | Integrate multiple sensing devices, implement room-specific lighting, and develop the physical structure. |
| Week of Dec 1 | Functional check-off: demonstrate the core interaction between room detection and lighting responses. |
| Dec 2–6 | Complete physical assembly, refine interactions, and prepare the final demonstration. |
| Dec 7 | Final presentation and interactive demonstration. |
| Dec 8–14 | Complete documentation, code archive, testing results, demonstration video, and reflections. |

### 1.4 Parts and Materials

Our initial plan considered PIR motion sensors and addressable RGB LEDs. During development, we switched to USB cameras and independently controlled LEDs to support both presence and posture recognition.

| Component | Quantity | Purpose |
| --- | --- | --- |
| Raspberry Pi 5 | 2 | Independent room monitoring and system control |
| USB Webcam | 2 | Detect presence and posture |
| SparkFun Pi Servo pHAT (PCA9685) | 1 | Control LED brightness |
| Red LED | 1 | Represent Room A |
| White LED | 1 | Represent Room B |
| Jumper Wires | As needed | Hardware connections |
| Power Supply | 2 | Power the Raspberry Pis |
| PLA Filament | As needed | Physical prototype fabrication |
| 3D-Printed Models | - | Simulate different household spaces |

### 1.5 Fall-back Plan

Our original fall-back plan included three possible adjustments:

1. If monitoring multiple rooms becomes too complicated, reduce the prototype to two simulated rooms with independent lighting responses.
2. If automatic activity recognition is unreliable, use simple presence detection and allow users to manually switch between activity states.
3. If the original pagoda-shaped enclosure cannot be completed on time, use a simplified physical structure while preserving the core lighting interaction.

### 1.6 Changes to the Original Plan

During development, we reduced the scope from monitoring multiple full-sized rooms to a controlled tabletop environment with two miniature rooms and figurines.

This adjustment made the system easier to demonstrate and test within the classroom setting while preserving the original interaction concept. We retained independent room monitoring and successfully implemented automatic lighting responses for standing, resting, and empty states.

Although the physical prototype evolved from our original concept, the essential experience remained the same: activity in a room produces a corresponding lighting response, allowing users to understand household presence through ambient visual feedback.
## 2. Functioning Project

### 2.1 Final Prototype

The final prototype of Living Pagoda consists of two main physical components: a miniature home environment and a two-story pagoda-shaped ambient lamp.

The miniature home contains two separate rooms:

- **Room A — Living Room:** A miniature table represents a shared living space.
- **Room B — Bedroom:** A miniature bed represents a private resting space.

Both rooms contain 3D-printed gold-colored figurines that represent household members. Two USB cameras independently monitor the rooms and detect the presence and posture of the figurines.

The pagoda-shaped lamp serves as a separate visual interface. Each floor corresponds to one of the two rooms, allowing users to understand room activity without directly observing the rooms.

In a real-world scenario, if we have additional rooms, we simply need to add more layers of pagoda-shaped ambient lamp with the corresponding number of Raspberry Pis and cameras and connect them to the pagoda located in the living room.


### 2.2 User Interaction

During the final presentation, we introduced the concept and explained the meanings of the different lighting patterns. Users were then invited to interact with the prototype by placing, removing, and repositioning the figurines themselves.

The system automatically responds to three different states:

| Figurine State | Lighting Response | Meaning |
| --- | --- | --- |
| Standing | Steady illumination | Someone is present and active in the room. |
| Lying down | Slow breathing light | Someone is present and resting. |
| Empty room | Gradually fades to off | The room is unoccupied. |

Users can change the states of both rooms independently and observe the corresponding lighting responses in real time.

The interaction requires no buttons, touchscreen, or manual state selection. Instead, physical actions are directly translated into ambient visual feedback.

### 2.3 Functional Features

The final prototype successfully implements the following features:

- Independent monitoring of two simulated rooms.
- Automatic presence and posture recognition.
- Wireless communication between two Raspberry Pis.
- Independent lighting control for each floor of the pagoda.
- Smooth breathing and fading lighting effects.
- Physical interaction through movable miniature figurines.

### 2.4 Current Limitations

The detection system remains sensitive to environmental lighting and camera positioning. During the final presentation, we restarted the detection programs before each demonstration to maintain a consistent starting state.

Although the prototype demonstrates the intended interaction successfully, further improvements in detection robustness would be necessary before deploying the system in a real household environment.

## 3. Documentation of Design Process

### 3.1 Initial Ideation

Our initial design was inspired by traditional Chinese pagodas and the need for non-intrusive communication between family members.

We explored how different floors of a pagoda could represent individual rooms and how lighting patterns could communicate room occupancy and activity without requiring a screen or direct communication.

Our initial sketches illustrate several interaction scenarios, including empty rooms, individual room occupancy, simultaneous occupancy, and resting states.

<img width="300" alt="sketch" src="https://github.com/user-attachments/assets/997f2a03-416e-419a-a93f-513d735f1c93" />

These sketches helped us establish three core interaction principles:

- Each room should be monitored independently.
- Lighting should communicate both presence and activity.
- The interaction should require minimal effort from users.

### 3.2 Physical Design and Fabrication

We designed and 3D-printed a two-story pagoda as the main output device. Each floor contains an independently controlled LED that represents one of the two monitored rooms.

We printed the window panels using translucent white filament to allow light to pass through the structure and create a softer visual effect.

To demonstrate the system within a controlled classroom environment, we also designed and printed a miniature home containing a living room and a bedroom. A miniature table and bed were added to distinguish the two spaces.

The colors of the miniature environment were intentionally selected to support computer vision:

- Black walls provide a relatively uniform background.
- Gold-colored figurines create strong visual contrast with the background.
- Separate rooms help reduce interference between the two cameras.

We also designed and printed camera enclosures to integrate the sensing devices into the physical prototype.
<img width="513" height="319" alt="Screenshot 2026-12-14 at 7 52 34 PM" src="https://github.com/user-attachments/assets/9a4135b6-ccd6-45ac-a45e-d60067a5b7bd" />

<img width="368" height="549" alt="Screenshot 2026-12-14 at 5 18 25 PM" src="https://github.com/user-attachments/assets/cafdc553-a811-4812-b176-01d6f554d750" />

### 3.3 Evolution of Detection Methods

We explored two main computer vision approaches during development: YOLO-based object detection and HSV color segmentation.

#### YOLO-Based Detection

Our initial implementation used a YOLO model with NCNN inference on the Raspberry Pi to detect human presence.

This approach allowed us to establish the basic interaction loop between camera input and LED output. However, the model was designed primarily for detecting people rather than miniature figurines. We also observed relatively high CPU usage and less responsive interactions during testing.

#### HSV Color Segmentation

After introducing gold-colored figurines into the miniature environment, we experimented with HSV color segmentation as a lightweight alternative.

The system identifies gold-colored regions, extracts their contours, and estimates the orientation of the largest detected object to distinguish standing and resting states.

| Aspect | YOLO | HSV Color Segmentation |
| --- | --- | --- |
| Detection method | Object recognition | Color and contour recognition |
| Computational cost | Higher | Lower |
| Responsiveness | Relatively slower during testing | More responsive |
| Sensitivity to lighting | Less directly dependent on color | More sensitive to lighting conditions |
| Suitability for our miniature environment | Inconsistent figurine detection | Better suited to the selected colors |

We selected HSV for the final demonstration because it provided more responsive interaction in our tabletop environment. However, its sensitivity to environmental lighting remained a limitation.

### 3.4 Distributed System Development

To simulate independent monitoring of different rooms, we developed a distributed system using two Raspberry Pis.

The master Raspberry Pi processes Camera A and controls both LEDs, while the second Raspberry Pi processes Camera B and communicates its detection results through MQTT.

During development, we encountered authentication problems when connecting to the shared MQTT broker. To resolve this issue, we configured our own Mosquitto broker on the master Raspberry Pi.

We also developed a web-based dashboard that displayed room states and LED brightness in real time. The dashboard was particularly useful during the functional check-off because it allowed us to monitor the system's behavior and verify communication between the two devices.

<img width="220"  alt="dashboard" src="https://github.com/user-attachments/assets/91506b6e-7e31-46a5-947e-6ef345dbfcb4" />


The dashboard was not used during the final presentation, as we wanted the physical pagoda to serve as the primary interaction interface.

### 3.5 Interaction and Stability Improvements

Throughout development, we repeatedly tested and refined the relationship between detection results and lighting responses.

#### Lighting Behavior

Our initial implementation only supported basic presence detection. We later introduced posture recognition and three lighting behaviors:

- Steady illumination for standing.
- Slow breathing illumination for resting.
- Gradual fading when a room becomes empty.

The gradual fading effect prevents abrupt lighting changes and supports a calmer ambient interaction.

#### Independent Camera Testing

During integration, we observed that activity in one room could sometimes appear to affect the lighting response of the other room.

To investigate this issue, we tested each camera separately before running both cameras simultaneously. We also examined detection logs and MQTT communication to distinguish detection errors from communication problems.

The system was designed with independent room states and LED channels to prevent direct interference between the two rooms.

#### State Confirmation

Another issue was occasional lighting flicker caused by unstable detection results. For example, an empty room could briefly be recognized as occupied, causing its LED to turn on again.

We first experimented with treating uncertain detection results as empty states. However, this could also interrupt valid interactions.

We then introduced a consecutive-state confirmation mechanism. A new state must be detected three consecutive times before the confirmed state changes.

| Detection Sequence | Lighting Behavior |
| --- | --- |
| STANDING → EMPTY → STANDING | Remains steadily illuminated |
| STANDING → EMPTY → EMPTY → EMPTY | Begins the fading process |
| EMPTY → STANDING → EMPTY | Remains off |
| EMPTY → STANDING → STANDING → STANDING | Turns on |
| UNKNOWN | Preserves the previously confirmed state |

This mechanism was introduced to reduce the impact of temporary detection errors while maintaining the intended lighting behavior.

### 3.6 Reflection and Future Improvements

Throughout this project, we learned that successful interactive systems require more than accurate sensor readings. The stability, responsiveness, and consistency of the feedback are equally important to the user experience.

Although HSV color segmentation was more responsive than YOLO in our miniature environment, it remained sensitive to lighting conditions, camera positioning, and temporary recognition errors. During the final presentation, we restarted the detection programs before individual demonstrations to maintain a consistent starting state.

If we were to continue developing Living Pagoda, our main priority would be improving the robustness of the detection model. We would explore more reliable presence and posture recognition methods that can operate under different lighting conditions without requiring frequent manual adjustments.

We would also test the system in real household environments rather than relying exclusively on miniature figurines.

Overall, the project allowed us to explore how computer vision, distributed communication, physical fabrication, and ambient lighting can work together to create a meaningful interactive experience.

## 4. Technical Documentation & Code Archive

### 4.1 System Architecture

Living Pagoda uses two Raspberry Pis to independently monitor two simulated rooms. The master Raspberry Pi processes Camera A, receives detection results from the second Raspberry Pi through MQTT, and controls both LEDs in the pagoda.

- **Master Raspberry Pi:** Monitors the living room, hosts the MQTT broker, and controls both LEDs.
- **Secondary Raspberry Pi:** Monitors the bedroom and publishes detection results to the master Raspberry Pi.
- **Pagoda Lamp:** Displays room occupancy and activity through independent lighting responses.

The system processes camera images locally and only transmits detection results through MQTT rather than transmitting camera footage.

### 4.2 Hardware Configuration

Both USB cameras are connected directly to their respective Raspberry Pis. The SparkFun Pi Servo pHAT, which uses a PCA9685 PWM controller, is installed on the master Raspberry Pi to control LED brightness.

| Component | Connection | Function |
| --- | --- | --- |
| Camera A | Master Pi USB | Living room detection |
| Camera B | Secondary Pi USB | Bedroom detection |
| PCA9685 | Master Pi I2C (0x40) | PWM lighting control |
| Red LED | PCA9685 Channel 15 | Living room lighting |
| White LED | PCA9685 Channel 10 | Bedroom lighting |

<img width="400" alt="IMG_0721" src="https://github.com/user-attachments/assets/f20b4bcc-999b-4b7f-83c2-80d444ad464d" />


### 4.3 Computer Vision and Interaction Logic

The final prototype uses HSV color segmentation to detect gold-colored figurines against a black background.

The detection process consists of the following steps:

1. Capture an image from the USB camera.
2. Convert the image from BGR to HSV color space.
3. Apply color thresholds to isolate the gold-colored regions.
4. Remove small regions and image noise using morphological operations.
5. Identify the largest contour and calculate its orientation.
6. Classify the detected object as standing, resting, empty, or unknown.
7. Update the corresponding room state and lighting response.

The master Raspberry Pi converts the confirmed room states into PWM brightness values.

Standing produces steady illumination, resting produces a periodic breathing effect, and an empty room triggers a gradual fading effect.

### 4.4 MQTT Communication

We use Mosquitto as the MQTT broker and Paho MQTT for communication between the two Raspberry Pis.

The broker runs locally on the master Raspberry Pi. The secondary Raspberry Pi sends room detection results through the following MQTT topic:

`IDD/livingpagoda/zz979-ys2473/roomB`

During the functional check-off, the master Raspberry Pi also published room states and lighting brightness to the dashboard topic:

`IDD/livingpagoda/zz979-ys2473/dashboard`

The dashboard was used as a development and monitoring tool rather than as part of the final physical interaction.

### 4.5 Code Archive

The following files contain the main software implementations developed throughout the project.

| File | Description |
| --- | --- |
| [main1.py](main1.py) | Final master Pi program using HSV detection, MQTT communication, and independent LED control. |
| [main_LED.py](main_LED.py) | Earlier YOLO-based implementation for presence detection. |
| [main_LED_gold_pose_v2.py](main_LED_gold_pose_v2.py) | Experimental implementation of gold-colored figurine posture recognition. |
| [dashboard.py](dashboard.py) | Flask server for monitoring room states and LED brightness. |
| [dashboard.html](dashboard.html) | Web dashboard interface used during the functional check-off. |
| [test_camera.py](test_camera.py) | Camera functionality testing. |
| [test_led.py](test_led.py) | Independent LED functionality testing. |

We retained earlier implementations to document our technical exploration and development process.

### 4.6 Software Setup and Execution

#### Required Software and Libraries

- Python 3
- OpenCV
- NumPy
- Paho MQTT
- Mosquitto MQTT Broker
- Adafruit Blinka
- Adafruit CircuitPython PCA9685

Flask is additionally required for the optional web dashboard, while Ultralytics and the NCNN model are required for the earlier YOLO-based implementation.

#### Step 1: Configure the MQTT Broker

Install and configure Mosquitto on the master Raspberry Pi. Enable authenticated connections from both Raspberry Pis and ensure that the two devices are connected to the same accessible network.

Check the broker status:

```
sudo systemctl status mosquitto
```

Identify the master Raspberry Pi's current IP address:

```
hostname -I
```

#### Step 2: Activate the Python Environment

Activate the Python virtual environment containing the required libraries on both Raspberry Pis.

```
source ../"Lab 5"/.venv/bin/activate
```

Configure the MQTT credentials in each terminal:

```
export MQTT_USER=pagoda
read -rs -p "MQTT password: " MQTT_PASSWORD
export MQTT_PASSWORD
echo
```

#### Step 3: Run the Master Raspberry Pi

Navigate to the project directory on the master Raspberry Pi and execute:

```
python main1.py --broker localhost --camera 0
```

The master Raspberry Pi begins monitoring Room A and waits for detection results from Room B.

#### Step 4: Run the Secondary Raspberry Pi

Navigate to the project directory on the secondary Raspberry Pi and execute:

```
python bedroom.py --broker <MASTER_PI_IP> --camera 0
```

Replace `<MASTER_PI_IP>` with the current IP address of the master Raspberry Pi.

Once both programs are running, the system independently detects activity in both rooms and updates the corresponding LEDs.

#### Step 5: Test Individual Components

To test the master Raspberry Pi independently without MQTT communication:

```
python main1.py --single
```

The camera and LED testing scripts can also be used to troubleshoot individual hardware components.

#### Optional: Run the Web Dashboard

The dashboard developed for the functional check-off can be launched on the master Raspberry Pi:

```
python dashboard.py --broker localhost --host 0.0.0.0
```

The dashboard can be accessed from a browser on the same network:

```
http://<MASTER_PI_IP>:5001
```

### 4.7 3D Design and Fabrication Files

All major physical components were fabricated using 3D printing. We used Bambu Studio to prepare the models for printing.

The physical components include:

- Two-story pagoda enclosure
- Translucent white window panels
- Miniature room enclosure
- Gold-colored figurines
- Miniature table and bed
- Camera enclosures

The fabrication files are archived alongside the software implementation to support future reproduction and modification of the prototype.

The following STL files contain the main physical components developed for the final prototype.

| File | Description |
| --- | --- |
| [Living_Pagoda.stl](Living_Pagoda.stl) | Final two-story pagoda enclosure used as the ambient lighting display. |
| [camera case.stl](camera%20case.stl) | Camera enclosure designed to integrate and position the USB camera within the physical prototype. |
| [Bed_and_Desk.stl](Bed_and_Desk.stl) | Combined STL file for the miniature bed and desk used to represent the bedroom and activity areas in the tabletop environment. |

We used Bambu Studio to prepare these models for 3D printing. The pagoda was printed with translucent window panels to diffuse the LED light, while the camera enclosure helped maintain a consistent camera position during detection.
### 4.8 Reproduction Notes

The current prototype relies on color-based detection. For reliable operation, the cameras should face the miniature rooms directly, with minimal background interference and consistent environmental lighting.

Camera positioning, figurine color, and lighting conditions can affect detection accuracy. The HSV thresholds, minimum contour area, and detection region can be adjusted through command-line arguments to accommodate different environments.

A more robust detection model would be necessary for deployment in a full-sized household environment.

## 5. User Testing & Video Demonstration

### 5.1 Testing Goals

The purpose of our user testing was to evaluate both the technical performance of Living Pagoda and the overall interaction experience.

We focused on the following questions:

- Can users understand the relationship between room activity and lighting patterns?
- Can users independently interact with the two simulated rooms?
- Is the lighting response sufficiently responsive and consistent?
- How well does the detection system perform under different environmental conditions?

### 5.2 Participants and Testing Stages

We conducted user testing at two different stages of project development.

| Testing Stage | Participants | Purpose |
| --- | --- | --- |
| Functional Check-off | 3 students from another project team | Evaluate core functionality and identify interaction problems. |
| Final Show (Dec 7) | Approximately 10 participants | Evaluate the overall interaction experience and final prototype performance. |

The two testing stages allowed us to evaluate the system during development and again after further refinement.

### 5.3 Testing Procedure

Before each demonstration, we briefly introduced the concept of Living Pagoda and explained the meanings of the different lighting patterns.

Participants were then invited to interact with the prototype themselves by:

- Placing figurines into either room.
- Changing figurines between standing and lying positions.
- Removing figurines from the rooms.
- Observing the corresponding lighting responses on the pagoda.

We observed the system's responsiveness, detection stability, and ability to represent different room states independently.

<img width="365" height="532" alt="Screenshot 2026-12-14 at 5 19 12 PM" src="https://github.com/user-attachments/assets/7c0e58d7-5d42-4652-b9b3-223247273f8a" />
<img width="500" height="300" alt="Screenshot 2026-12-14 at 5 20 40 PM" src="https://github.com/user-attachments/assets/a101e5f4-215b-40ba-9514-498db73d83c8" />

### 5.4 User Feedback and Observations

The main improvement suggested by participants was the responsiveness of the interaction. In some situations, the system did not immediately recognize changes in the figurines' positions or postures.

This feedback was consistent with the technical challenges we encountered throughout development.

We also observed that the detection system performed most reliably during functional testing in a dark room. Under the less controlled lighting conditions of the final exhibition, recognition was less consistent.

| Finding | Implication |
| --- | --- |
| Delayed lighting responses | Detection responsiveness needs improvement. |
| Inconsistent recognition under different lighting conditions | The current HSV-based approach is sensitive to environmental changes. |
| More reliable detection in a dark room | Controlled lighting and reduced visual interference benefit the current prototype. |

### 5.5 Iteration and Future Improvements

Based on our development tests, we refined the detection thresholds and introduced state-confirmation mechanisms to reduce unwanted lighting changes caused by temporary detection errors.

However, the final user testing revealed that recognition stability and responsiveness remained the main limitations of the prototype.

For future development, we would focus on:

- Developing a more robust presence and posture detection model.
- Reducing sensitivity to environmental lighting.
- Improving response time while maintaining stable lighting behavior.
- Testing the system in real household environments.

The testing process helped us understand that a successful ambient interaction depends not only on whether the system works, but also on whether its responses are timely, reliable, and predictable.

### 5.6 Video Demonstration

We recorded videos to document the functionality and interaction process of Living Pagoda.

[Watch the Living Pagoda video demonstration](https://drive.google.com/file/d/1HvnHDBjKJPX7zxBTOkHqfFDIzA7VEr51/view?usp=sharing)

