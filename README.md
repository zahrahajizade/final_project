<div align="center">

# Temperature Monitoring & Forecasting

**Arduino Uno · DHT22 · Django · SQLite · TensorFlow / Keras**

[Read the project report in Persian (PDF, 103 pages)](report.pdf) · [Arduino sketch](arduino/Temperature_Monitor/Temperature_Monitor.ino) · [Forecasting code](webpage/predict_max.py)

</div>

I built this dashboard for my bachelor's final project to answer two questions on one screen. **What does the sensor measure right now?** And **what can past temperatures tell us about the next day's high and low in a selected city?**

The central reading comes from a physical sensor. The city selector switches between historical records for **Yasuj** and **Esfahan**, so changing the city leaves the local reading unchanged.

<p align="center">
  <img src="docs/images/dashboard.png" width="720" alt="Original dashboard showing a local temperature of 27 °C and 37% humidity, with Esfahan selected and model estimates along the bottom">
</p>

*Original demonstration, December 2023. The lower row shows model outputs from the prototype.*

## From sensor to screen

| Stage | What happens | Source |
|---|---|---|
| Measure | An Arduino Uno reads temperature and relative humidity every two seconds. | [Sketch](arduino/Temperature_Monitor/Temperature_Monitor.ino) |
| Transfer | The board sends labeled readings over USB serial at 9600 baud. | [Django view](webpage/views.py) |
| Store | SQLite holds temperature, date, time and location. Humidity is shown live. | [Data model](webpage/models.py) |
| Estimate | Two LSTM networks estimate temperature extremes from the selected city's history. | [Low](webpage/predict_min.py) · [High](webpage/predict_max.py) |
| Display | JavaScript polls the weather endpoint every nine seconds and updates the dashboard. | [JavaScript](static/jj.js) · [Template](webpage/templates/webpage/front_web_proj.html) |

## Hardware and serial format

<img align="right" width="350" src="docs/images/wiring.png" alt="Arduino Uno connected to the AM2302 sensor, with the data line on digital pin 2">

| DHT22 / AM2302 | Arduino Uno |
|---|---|
| VCC | 5V |
| DATA | D2 |
| GND | GND |

The [sketch](arduino/Temperature_Monitor/Temperature_Monitor.ino) was reconstructed from page 12 of the report. The original Django parser expects **humidity first**, including the labels and spaces shown here.

```text
Humidity: 29.70 %, Temp: 18.50 Celsius
```

<br clear="right">

## Data and forecasting

The two spreadsheets contain **512 readings** in total. Each series covers 32 days with eight readings per day, spaced three hours apart.

| City | Spreadsheet dates (inclusive) | Excel rows | SQLite rows |
|---|---|---:|---:|
| [Esfahan](database_esfahan.xlsx) | 15 Aug – 15 Sep 2023 | 256 | 352 |
| [Yasuj](database_yasuj.xlsx) | 14 Oct – 14 Nov 2023 | 256 | 260 |

The SQLite snapshot contains 612 records, including observations beyond the spreadsheet dates. The two sources overlap. The original web app attempts to save local readings under Yasuj at three-hour boundaries when the browser requests data during the scheduled minute.

Both models scale temperature values and process sequences of ten observations. The minimum model uses three LSTM layers and Huber loss. The maximum model uses five LSTM layers, batch normalization, dropout and mean squared error.

> **How to interpret the results**  
> The original project aimed to predict the next day's extremes. In the archived implementation, nine of the ten observations used to define each target also appear in its input. The displayed estimates and percentages in the report therefore do not establish next-day forecast accuracy. A stronger evaluation would use disjoint input and target windows, chronological test dates and errors in °C against a persistence baseline.

## Running the original prototype locally

1. Connect the board as shown above. Install the Adafruit DHT sensor library and its dependencies in Arduino IDE. Upload the included sketch if your board does not already emit the labeled format.
2. Check the output at 9600 baud, then close Serial Monitor to release the port. In [views.py](webpage/views.py), replace `COM7` with the port assigned to your board.
3. Recreate the historical Python environment. The original dependency list targets Django 4.2 and TensorFlow 2.15. It includes Windows-specific packages and the deprecated `sklearn` placeholder. For a minimal Windows setup with Python 3.11, use the commands below.

```cmd
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install Django==4.2.6 djangorestframework==3.14.0 pyserial==3.5 tensorflow==2.15.0 numpy==1.26.2 pandas==2.1.3 scikit-learn==1.3.2 openpyxl==3.1.2
python manage.py check
python manage.py runserver
```

4. Open [localhost:8000](http://127.0.0.1:8000/). Selecting a city and pressing the green button starts training inside the request. This may take several minutes. Back up `best_model.h5` beforehand because training can replace the checkpoint.

This is a historical, local development setup. Keep it on localhost. Review dependencies, credentials and database contents before any deployment.

## Inside the report

The [full Persian report](report.pdf) documents the build from wiring to the final interface.

| Pages | Topic |
|---|---|
| 7–17 | Hardware, wiring, Arduino sketch and serial output |
| 18–54 | Django, API views, database models and migrations |
| 55–79 | HTML, CSS, JavaScript and spreadsheet import |
| 80–95 | Temperature forecasting and LSTM implementation |
| 96–103 | Screenshots from the original demonstration |

**Zahra Hajizadeh** · Yasouj University · Bachelor's final project · December 2023
