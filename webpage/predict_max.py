
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout, Input
from tensorflow.keras.losses import MeanSquaredError
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau


def max_pred(data, time_steps=10, horizon=8, epochs=100, batch_size=16):
    """
    Predict the maximum temperature over the next 24 hours.

    Input:
        Historical temperature observations, sampled every 3 hours.

    Output:
        Maximum predicted temperature over the next 8 observations.
    """

    values = np.asarray(data, dtype=np.float32).reshape(-1)

    if not np.all(np.isfinite(values)):
        raise ValueError("Temperature data contains invalid values.")

    if len(values) < 40:
        raise ValueError(
            "At least 40 historical observations are required."
        )

    if np.any(values < -50) or np.any(values > 60):
        raise ValueError("Temperature values are outside the expected range.")

    # Chronological split.
    split_index = int(len(values) * 0.8)

    if split_index <= time_steps + horizon:
        raise ValueError("Not enough training observations.")

    # Fit scaler only on training observations.
    scaler = MinMaxScaler()
    scaler.fit(values[:split_index].reshape(-1, 1))

    scaled = scaler.transform(values.reshape(-1, 1)).flatten()

    # Generate future-only targets.
    X, y = [], []
    target_starts, target_ends = [], []

    for i in range(len(scaled) - time_steps - horizon + 1):
        input_end = i + time_steps
        target_end = input_end + horizon

        X.append(scaled[i:input_end])

        # Maximum of the NEXT 8 observations.
        y.append(np.max(scaled[input_end:target_end]))

        target_starts.append(input_end)
        target_ends.append(target_end)

    X = np.asarray(X, dtype=np.float32).reshape(-1, time_steps, 1)
    y = np.asarray(y, dtype=np.float32)

    target_starts = np.asarray(target_starts)
    target_ends = np.asarray(target_ends)

    # Chronological train/test separation.
    train_mask = target_ends <= split_index
    test_mask = target_starts >= split_index

    X_train, y_train = X[train_mask], y[train_mask]
    X_test, y_test = X[test_mask], y[test_mask]

    if len(X_train) < 20 or len(X_test) < 1:
        raise ValueError("Not enough independent training/test sequences.")

    # Validation data comes from the end of training data.
    validation_size = max(1, int(len(X_train) * 0.15))

    if len(X_train) - validation_size < 10:
        raise ValueError("Not enough training sequences.")

    X_fit = X_train[:-validation_size]
    y_fit = y_train[:-validation_size]

    X_val = X_train[-validation_size:]
    y_val = y_train[-validation_size:]

    # Lightweight LSTM architecture.
    model = Sequential([
        Input(shape=(time_steps, 1)),
        LSTM(32),
        Dropout(0.15),
        Dense(16, activation="relu"),
        Dense(1, activation="linear")
    ])

    model.compile(
        optimizer=Adam(learning_rate=0.001),
        loss=MeanSquaredError()
    )

    callbacks = [
        EarlyStopping(
            monitor="val_loss",
            patience=15,
            restore_best_weights=True
        ),
        ReduceLROnPlateau(
            monitor="val_loss",
            factor=0.5,
            patience=6,
            min_lr=0.00005
        )
    ]

    model.fit(
        X_fit,
        y_fit,
        validation_data=(X_val, y_val),
        epochs=epochs,
        batch_size=min(batch_size, len(X_fit)),
        shuffle=False,
        callbacks=callbacks,
        verbose=0
    )

    # Evaluate on unseen future targets.
    test_scaled = model.predict(X_test, verbose=0)

    test_predictions = scaler.inverse_transform(test_scaled).flatten()
    test_actual = scaler.inverse_transform(
        y_test.reshape(-1, 1)
    ).flatten()

    mae = mean_absolute_error(test_actual, test_predictions)
    rmse = np.sqrt(mean_squared_error(test_actual, test_predictions))

    # Persistence baseline: maximum of the latest 8 observed temperatures.
    baseline = np.array([
        np.max(values[start - horizon:start])
        for start in target_starts[test_mask]
    ])

    baseline_mae = mean_absolute_error(test_actual, baseline)

    print(f"Maximum temperature - MAE: {mae:.3f} C")
    print(f"Maximum temperature - RMSE: {rmse:.3f} C")
    print(f"Persistence baseline MAE: {baseline_mae:.3f} C")

    # Forecast the next 24 hours.
    latest_input = scaled[-time_steps:].reshape(1, time_steps, 1)

    future_prediction = model.predict(latest_input, verbose=0)

    result = scaler.inverse_transform(future_prediction)[0, 0]

    return round(float(result), 2)
