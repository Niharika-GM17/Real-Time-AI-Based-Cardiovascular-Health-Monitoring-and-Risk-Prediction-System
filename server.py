
from flask import Flask, jsonify, render_template
from cardioguard.generator import generate_reading
from cardioguard.model import train_model, features

app = Flask(__name__)

model = train_model()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/api/reading")
def get_reading():
    reading = generate_reading()

    prediction = int(model.predict(features(reading))[0] == -1)

    response = {
        "timestamp": reading["timestamp"],
        "heart_rate": int(reading["heart_rate"]),
        "systolic_bp": int(reading["systolic_bp"]),
        "diastolic_bp": int(reading["diastolic_bp"]),
        "spo2": int(reading["spo2"]),
        "ecg": [float(x) for x in reading["ecg"]],
        "anomaly": bool(prediction)
    }

    return jsonify(response)

if __name__ == "__main__":
    app.run(debug=True)
