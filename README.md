# Temperature Monitoring & Forecasting

**Arduino Uno · DHT22 · Django · SQLite · TensorFlow / Keras**

<p align="center">

[Project Report (PDF)](report.pdf) · [Arduino Sketch](Temperature_Monitor.ino) · [Minimum Temperature Model](webpage/predict_min.py) · [Maximum Temperature Model](webpage/predict_max.py)

</p>

---

## Overview

Temperature Monitoring & Forecasting is an academic project originally developed as my Bachelor's final project in December 2023.

The system integrates an Arduino-based temperature and humidity monitoring device with a Django web application and LSTM-based deep learning models.

It was designed to address two main questions:

1. What are the current temperature and relative humidity measurements?
2. Can historical temperature observations help estimate the next day's minimum and maximum temperatures in a selected city?

The system uses an Arduino Uno equipped with a DHT22 (AM2302) sensor to collect real-time environmental measurements. Django handles backend operations, database management, sensor communication, and interaction with the frontend.

Users can switch between historical weather datasets for **Yasuj** and **Esfahan**, while local sensor measurements remain independent of the selected city.

<p align="center">
  <img src="dashboard.png" width="720" alt="Original temperature monitoring dashboard showing temperature, humidity, city selection, and forecasting outputs">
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
| Forecasting | Uses two independent LSTM models to estimate minimum and maximum temperatures. | TensorFlow / Keras |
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

During later hardware testing, a comma-separated format was also used:

```text
23.00,45.40
```

**Serial compatibility note:** These are different formats. The Arduino output and Django serial parser must use the same format for successful communication. The corresponding parser must also interpret temperature and humidity in the correct order.

## Software Architecture

The backend is developed using Django and Django REST Framework.

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Django | Backend web framework |
| Django REST Framework | API development |
| SQLite | Database management |
| TensorFlow / Keras | Deep learning implementation |
| NumPy and Pandas | Data processing |
| Scikit-learn | Data preprocessing and evaluation |
| JavaScript | Dynamic dashboard updates |
| HTML / CSS | User interface |

### Main Project Components

| Component | Description |
|---|---|
| `config/` | Django project configuration |
| `webpage/` | Views, models, URLs, templates, and forecasting scripts |
| `static/` | CSS, JavaScript, and interface assets |
| `database_files/` | Additional project database files |
| `best_model.h5` | Model checkpoint from the original implementation |
| `db.sqlite3` | SQLite database |
| `database_esfahan.xlsx` | Historical Esfahan dataset |
| `database_yasuj.xlsx` | Historical Yasuj dataset |

## Historical Data

The project uses two historical temperature datasets.

Each spreadsheet contains 256 observations, representing approximately 32 days of measurements with eight observations per day, spaced three hours apart.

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

### 1. Original Implementation (December 2023)

The original project included two different LSTM architectures.

**Minimum Temperature Prediction**

- Three LSTM layers.
- Temperature scaling using MinMaxScaler.
- Input sequences containing ten observations.
- Huber loss function.

**Maximum Temperature Prediction**

- Five LSTM layers.
- Batch normalization.
- Dropout regularization.
- Temperature scaling using MinMaxScaler.
- Input sequences containing ten observations.
- Mean Squared Error (MSE) loss.

These implementations and their experimental results are documented in the original Bachelor's project report.

### Limitations Identified in the Original Implementation

A subsequent review of the original forecasting code identified several methodological limitations:

- Input sequences and prediction targets overlapped.
- The original maximum-temperature implementation fitted the scaler using the complete dataset before validation.
- The evaluation procedures did not provide a reliable estimate of next-day forecasting performance.
- The reported percentages should not be interpreted as standard forecasting accuracy metrics.

In particular, nine of the ten observations used to define each original target also appeared in its input sequence.

Consequently, the original experimental outputs do not establish reliable next-day forecasting accuracy.

### 2. Post-Project Improvements

Following the completion of the original Bachelor's project, the forecasting component was reviewed and updated to improve its methodology.

The current repository contains updated versions of both forecasting modules.

**Updated Minimum Temperature Model**

Implementation: [`predict_min.py`](webpage/predict_min.py)

**Updated Maximum Temperature Model**

Implementation: [`predict_max.py`](webpage/predict_max.py)

Both updated models use the same general forecasting strategy:

| Component | Updated Implementation |
|---|---|
| Input window | 10 historical observations |
| Forecast horizon | 8 future observations |
| Sampling interval | 3 hours |
| Forecast period | 24 hours |
| LSTM architecture | One LSTM layer with 32 units |
| Regularization | Dropout (0.15) |
| Dense layer | 16 units |
| Output | One continuous temperature value |
| Optimizer | Adam |
| Learning rate | 0.001 |
| Early stopping | Enabled |

The minimum-temperature model uses Huber loss, while the maximum-temperature model uses Mean Squared Error.

The models independently estimate:

- The minimum temperature across the next eight observations.
- The maximum temperature across the next eight observations.

### Improvements in the Updated Implementation

The main methodological improvements include:

1. **Non-overlapping input and target windows:** The eight future observations used to define each target are excluded from the ten-observation input sequence.

2. **Chronological data splitting:** Training and testing observations are separated according to their temporal order.

3. **Training-only normalization:** MinMaxScaler is fitted exclusively on training observations.

4. **Simplified model architecture:** The updated models use smaller LSTM architectures more appropriate for limited historical datasets.

5. **Early stopping:** Training can stop when validation performance no longer improves.

6. **Learning-rate adjustment:** ReduceLROnPlateau is used to reduce the learning rate when validation loss stops improving.

7. **Forecast evaluation:** MAE and RMSE are calculated on chronologically unseen targets.

8. **Baseline comparison:** Model performance is compared against a persistence baseline based on the most recent eight observations.

### Evaluation and Scientific Considerations

The updated implementation provides a more appropriate experimental framework than the original version.

However, the available historical datasets are relatively small, and the forecasting performance has not yet been established through extensive independent testing.

The reported MAE and RMSE values should therefore be evaluated alongside the persistence baseline. The updated implementation should not be considered a validated operational forecasting system without further experiments on additional unseen data.

The forecasting functions retain their original interfaces:

```python
max_pred(data)
min_pred(data)
```

Both functions return a single floating-point temperature value in degrees Celsius, preserving compatibility with the original Django calling structure.

**Important:** The updated forecasting implementation is a post-project improvement. It should not be confused with the original methodology or experimental results presented in the December 2023 report.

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
2. Install the required DHT sensor library and its dependencies in Arduino IDE.
3. Upload the Arduino sketch.
4. Open Serial Monitor and verify the sensor output at 9600 baud.
5. Close Serial Monitor before starting Django.
6. Update the serial port configuration in `webpage/views.py` to match the assigned COM port.
7. Ensure that the Arduino output format matches the Django serial parser.

### 5. Run Django

```bash
python manage.py check

python manage.py runserver
```

Open the application in your browser:

[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

**Note:** The original forecasting workflow performs model training during request handling. This can take several minutes. The updated forecasting modules also train their models when called. Back up important project files before running experiments.

The instructions above describe a historical local development setup, not a production deployment guide. Dependency compatibility should be verified before running the project in a newer Python environment.

## Project Report

The complete Persian technical report documents the original academic implementation, including hardware configuration, software architecture, experiments, and forecasting methodology.

**[Read the Full Bachelor's Project Report (PDF – 103 Pages)](report.pdf)**

| Pages | Contents |
|---|---|
| 7–17 | Hardware components, Arduino connections, and sensor readings |
| 18–54 | Django backend, API views, database models, and migrations |
| 55–79 | HTML, CSS, JavaScript, and data import |
| 80–95 | Original temperature forecasting and LSTM implementation |
| 96–103 | Original application screenshots and final demonstration |

The report documents the original December 2023 project. The forecasting improvements described in this README were introduced after the original report was completed and are not represented as original experimental results.

## Future Improvements

Potential directions for extending the project include:

- Collecting larger and more diverse weather datasets.
- Evaluating forecasting models on additional unseen dates.
- Comparing LSTM with GRU, XGBoost, and statistical baselines.
- Improving real-time sensor data management.
- Introducing interactive historical temperature visualizations.
- Improving model training and inference efficiency.
- Deploying the application using a production-ready architecture.

## Author

**Zahra Hajizadeh**

Bachelor's Final Project  
Yasuj University  
December 2023

**Research Interests:** Artificial Intelligence · Deep Learning · Time Series Forecasting · Computer Vision · Vision-Language Models

---

*This repository preserves the original academic implementation and its accompanying documentation while also providing subsequent methodological improvements to the forecasting component. Original results and later modifications are distinguished to maintain transparency and reproducibility.*
