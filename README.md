# Temperature Monitoring & Forecasting

**Arduino Uno · DHT22 · Django · SQLite · TensorFlow / Keras**

<p align="center">
  <a href="report.pdf">Project Report (PDF)</a> ·
  <a href="Temperature_Monitor.ino">Arduino Sketch</a> ·
  <a href="webpage/predict_max.py">Forecasting Code</a>
</p>

---

## Overview

I developed this temperature monitoring and forecasting system as my Bachelor's final project.

The project combines a physical temperature and humidity sensor with a web-based dashboard and deep learning models to explore two main questions:

1. What are the current temperature and relative humidity measurements?
2. Can historical temperature observations help estimate the next day's minimum and maximum temperatures in a selected city?

The system uses an Arduino Uno equipped with a DHT22 (AM2302) sensor to collect real-time environmental measurements. A Django application handles data processing, database operations, and communication with the frontend.

Users can switch between historical weather datasets for **Yasuj** and **Esfahan**, while the local sensor readings remain independent of the selected city.

<p align="center">
  <img src="dashboard.png" width="720" alt="Original temperature monitoring dashboard showing 27 degrees Celsius and 37 percent humidity, with Esfahan selected and model estimates">
</p>

<p align="center">
  <em>Original project demonstration, December 2023.</em>
</p>

## System Architecture

The project follows a sensor-to-dashboard architecture consisting of five main stages.

| Stage | Description | Implementation |
|---|---|---|
| Measurement | Reads temperature and relative humidity every two seconds. | Arduino Uno + DHT22 |
| Communication | Transfers sensor measurements through USB serial communication at 9600 baud. | Serial Communication |
| Storage | Stores temperature, date, time, and location information. | Django + SQLite |
| Forecasting | Uses two LSTM-based models to estimate minimum and maximum temperatures. | TensorFlow / Keras |
| Visualization | Displays real-time measurements and forecasting results. | HTML, CSS, JavaScript |

### Hardware Components

- Arduino Uno
- DHT22 / AM2302 temperature and humidity sensor
- USB cable
- Jumper wires

### Sensor Connections

<p align="center">
  <img src="wiring.png" width="650" alt="Arduino Uno connected to a DHT22 AM2302 sensor">
</p>

| DHT22 Pin | Arduino Uno Pin |
|---|---|
| VCC | 5V |
| DATA | Digital Pin 2 |
| GND | GND |

The Arduino sketch is available in [`Temperature_Monitor.ino`](Temperature_Monitor.ino).

The original Django implementation expects a labeled, humidity-first serial message:

```text
Humidity: 29.70 %, Temp: 18.50 Celsius
```

**Serial compatibility note:** During later hardware testing, a comma-separated format was also used:

```text
23.00,45.40
```

These are different formats. The Arduino output and Django serial parser must use the same format for successful communication.

## Software Architecture

The backend is developed using Django and Django REST Framework.

The main technologies include:

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend web framework |
| Django REST Framework | API development |
| SQLite | Database management |
| TensorFlow / Keras | Deep learning implementation |
| NumPy and Pandas | Data processing |
| Scikit-learn | Data preprocessing |
| JavaScript | Dynamic dashboard updates |
| HTML / CSS | User interface |

### Main Project Components

| Component | Description |
|---|---|
| `config/` | Django project configuration |
| `webpage/` | Views, models, URLs, templates, and forecasting scripts |
| `static/` | CSS, JavaScript, and interface assets |
| `database_files/` | Additional project database files |
| `best_model.h5` | Saved Keras model checkpoint |
| `db.sqlite3` | SQLite database |
| `database_esfahan.xlsx` | Historical Esfahan dataset |
| `database_yasuj.xlsx` | Historical Yasuj dataset |

## Historical Data

The project uses two historical temperature datasets.

Each spreadsheet contains 256 observations, representing approximately 32 days of measurements with eight observations per day.

| City | Date Range | Observations |
|---|---|---:|
| Esfahan | August 15 – September 15, 2023 | 256 |
| Yasuj | October 14 – November 14, 2023 | 256 |
| **Total** | | **512** |

The original SQLite database contains 612 records, including additional observations beyond the spreadsheet data. The database and spreadsheets are not identical and contain overlapping records.

The historical datasets are available here:

- [Esfahan Dataset](database_esfahan.xlsx)
- [Yasuj Dataset](database_yasuj.xlsx)
- [SQLite Database](db.sqlite3)

## Deep Learning and Temperature Forecasting

The forecasting component uses two separate Long Short-Term Memory (LSTM) neural networks.

LSTM is a type of recurrent neural network designed to learn temporal patterns and dependencies in sequential data.

The original implementation contains:

**1. Minimum Temperature Prediction**

- Three LSTM layers.
- Temperature scaling.
- Input sequences containing ten observations.
- Huber loss function.

Implementation: [`predict_min.py`](webpage/predict_min.py)

**2. Maximum Temperature Prediction**

- Five LSTM layers.
- Batch normalization.
- Dropout regularization.
- Temperature scaling.
- Input sequences containing ten observations.
- Mean Squared Error (MSE) loss.

Implementation: [`predict_max.py`](webpage/predict_max.py)

### Important Evaluation Limitation

The original implementation was designed to estimate the next day's minimum and maximum temperatures.

However, inspection of the archived forecasting code revealed an important limitation: nine of the ten observations used to define each target also appear in its input sequence.

Consequently, the reported model outputs and percentages should not be interpreted as reliable evidence of next-day forecasting accuracy.

A more rigorous evaluation would require:

- Non-overlapping input and target windows.
- Chronological training, validation, and test splits.
- Comparison against a persistence baseline.
- MAE, RMSE, and R² evaluation metrics.
- Testing on unseen future dates.

These improvements are important directions for future development.

## Running the Original Project Locally

The following instructions describe the historical local development environment.

### Requirements

- Python 3.11
- Arduino IDE
- Arduino Uno
- DHT22 sensor
- USB serial connection

### 1. Clone the Repository

```bash
git clone https://github.com/zahrahajizade/final_project.git

cd final_project
```

### 2. Create a Virtual Environment

```bash
py -3.11 -m venv .venv

.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
python -m pip install --upgrade pip

python -m pip install Django==4.2.6 djangorestframework==3.14.0 pyserial==3.5 tensorflow==2.15.0 numpy==1.26.2 pandas==2.1.3 scikit-learn==1.3.2 openpyxl==3.1.2
```

### 4. Configure Arduino Communication

1. Connect the Arduino Uno to the computer.
2. Upload the Arduino sketch using Arduino IDE.
3. Open Serial Monitor and verify the sensor output at 9600 baud.
4. Close Serial Monitor before starting Django.
5. Update the serial port configuration in `webpage/views.py` to match the assigned COM port.
6. Ensure that the Arduino output format matches the Django serial parser.

### 5. Run Django

```bash
python manage.py check

python manage.py runserver
```

Open the application in your browser:

[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

**Note:** The original forecasting implementation performs model training during the request-handling process. This can take several minutes. Back up `best_model.h5` before running the original training workflow.

The instructions above describe the historical prototype and are not a production deployment guide. Dependency compatibility should be verified before running the project in a newer Python environment.

## Project Report

The complete Persian technical report documents the implementation, experiments, hardware configuration, software architecture, and forecasting methodology.

**[Read the Full Project Report (PDF – 103 Pages)](report.pdf)**

| Pages | Contents |
|---|---|
| 7–17 | Hardware components, Arduino connections, and sensor readings |
| 18–54 | Django backend, API views, database models, and migrations |
| 55–79 | HTML, CSS, JavaScript, and data import |
| 80–95 | Temperature forecasting and LSTM implementation |
| 96–103 | Original application screenshots and final demonstration |

## Future Improvements

Potential directions for extending the project include:

- Collecting larger and more diverse weather datasets.
- Improving the temporal forecasting methodology.
- Comparing LSTM with GRU, XGBoost, and statistical baselines.
- Introducing proper chronological evaluation.
- Improving real-time sensor data management.
- Adding interactive historical temperature visualizations.
- Deploying the application using a production-ready architecture.

## Author

**Zahra Hajizadeh**

Bachelor's Final Project  
Yasuj University

**Research Interests:** Artificial Intelligence · Deep Learning · Time Series Forecasting · Computer Vision · Vision-Language Models

---

*This repository presents the original academic implementation and its accompanying documentation. The historical code, datasets, and reported results are preserved for transparency and reproducibility.*
