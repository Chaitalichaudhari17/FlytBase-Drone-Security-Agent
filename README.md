# FlytBase Drone Security Analyst Agent

## Project Overview
An AI-powered Drone Security Analyst prototype that analyzes video frames, identifies objects and activities, monitors simulated drone telemetry, and generates security and safety alerts through an interactive dashboard.

## Features
- Video frame extraction and indexing
- AI-based frame analysis using Gemini Vision
- Object and activity descriptions
- Security event detection
- Simulated drone telemetry monitoring
- Low-battery safety alert detection
- Combined security report generation in CSV and JSON
- Interactive Streamlit security dashboard
- Frame explorer, alerts, telemetry charts, and rule-based Search & Ask

## Technology Stack
- Python
- OpenCV
- Google Gemini Vision API
- Pandas
- Streamlit
- Plotly
- CSV and JSON

## Project Structure
```text
FlytBase_Drone_Security_Agent/
├── app.py
├── src/
│   ├── vision_agent.py
│   ├── event_detection_agent.py
│   ├── telemetry_agent.py
│   └── agent_supervisor.py
├── data/
│   ├── videos/
│   ├── frames/
│   ├── events/
│   ├── telemetry/
│   └── reports/
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/Chaitalichaudhari17
cd FlytBase_Drone_Security_Agent
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure your Gemini API key securely using an environment variable or Streamlit Secrets.

## Run the Dashboard

```bash
streamlit run app.py
```

## Prototype Results
- 8 video frames processed
- 6 frames successfully analyzed
- 2 frames marked unavailable for analysis
- Simulated telemetry monitoring performed
- Low-battery safety alert generated
- Combined security report available in CSV and JSON

## Limitations
This is a prototype using recorded video and simulated telemetry. It does not provide continuous live drone monitoring, actual drone control, or persistent object tracking. Vision analysis and event detection may require further validation.

## Future Improvements
- Live drone video and telemetry integration
- Improved security event classification
- Persistent object tracking
- More robust AI-based alert reasoning
- Advanced natural language query support

## Author
Developed as part of the FlytBase Agentic AI Engineer Hiring Assignment.
