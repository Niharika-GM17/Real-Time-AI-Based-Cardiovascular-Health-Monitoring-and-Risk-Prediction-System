
/* ==========================================
   CARDIOGUARD - JAVASCRIPT
   Live Monitoring and Dashboard Analytics
========================================== */

let monitoring = false;
let timer = null;

// Store recent readings
const history = {
    labels: [],
    heartRate: [],
    systolic: [],
    spo2: []
};


/* ==========================================
   ECG CHART
========================================== */

const ecgChart = new Chart(
    document.getElementById("ecgChart"),
    {
        type: "line",

        data: {
            labels: [],

            datasets: [{
                label: "ECG Signal",
                data: [],
                borderColor: "#16b8a6",
                borderWidth: 1.7,
                pointRadius: 0,
                tension: 0.15,
                fill: false
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                x: {
                    display: false
                },

                y: {
                    grid: {
                        color: "#edf1f6"
                    },

                    ticks: {
                        color: "#8290a5"
                    }
                }
            }
        }
    }
);


/* ==========================================
   VITAL SIGNS HISTORY CHART
========================================== */

const historyChart = new Chart(
    document.getElementById("historyChart"),
    {
        type: "line",

        data: {
            labels: [],

            datasets: [
                {
                    label: "Heart Rate (BPM)",
                    data: [],
                    borderColor: "#ed6680",
                    backgroundColor: "transparent",
                    borderWidth: 2,
                    tension: 0.35
                },

                {
                    label: "SpO₂ (%)",
                    data: [],
                    borderColor: "#279cce",
                    backgroundColor: "transparent",
                    borderWidth: 2,
                    tension: 0.35
                },

                {
                    label: "Systolic BP (mmHg)",
                    data: [],
                    borderColor: "#8c7bea",
                    backgroundColor: "transparent",
                    borderWidth: 2,
                    tension: 0.35
                }
            ]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            interaction: {
                mode: "index",
                intersect: false
            },

            plugins: {
                legend: {
                    position: "bottom",

                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                }
            },

            scales: {
                x: {
                    grid: {
                        display: false
                    }
                },

                y: {
                    grid: {
                        color: "#edf1f6"
                    }
                }
            }
        }
    }
);


/* ==========================================
   FETCH NEW READING FROM PYTHON
========================================== */

async function fetchReading() {

    if (!monitoring) return;

    try {

        document.getElementById("connectionStatus").textContent =
            "Connecting...";

        const response = await fetch("/api/reading");

        if (!response.ok) {
            throw new Error("Unable to retrieve reading");
        }

        const data = await response.json();


        // Update heart rate
        document.getElementById("heartRate").textContent =
            data.heart_rate;


        // Update blood pressure
        document.getElementById("bloodPressure").textContent =
            `${data.systolic_bp}/${data.diastolic_bp}`;


        // Update oxygen saturation
        document.getElementById("spo2").textContent =
            data.spo2;


        // Update ECG status
        document.getElementById("ecgStatus").textContent =
            "Active";


        // Update connection status
        document.getElementById("connectionStatus").textContent =
            "Connected";


        // Update ECG chart
        ecgChart.data.labels =
            data.ecg.map((_, index) => index);

        ecgChart.data.datasets[0].data =
            data.ecg;

        ecgChart.update("none");


        // Update AI anomaly alert
        updateAlert(data.anomaly);


        // Store reading history
        history.labels.push(data.timestamp);
        history.heartRate.push(data.heart_rate);
        history.systolic.push(data.systolic_bp);
        history.spo2.push(data.spo2);


        // Retain only the latest 20 readings
        if (history.labels.length > 20) {

            Object.values(history).forEach(array => {
                array.shift();
            });

        }


        // Refresh analytics chart
        updateHistoryChart();


    } catch (error) {

        document.getElementById("connectionStatus").textContent =
            "Connection Error";

        console.error("CardioGuard Error:", error);

    }
}


/* ==========================================
   AI ANOMALY ALERT
========================================== */

function updateAlert(anomaly) {

    const alertBox = document.getElementById("alertBox");

    if (anomaly) {

        alertBox.className = "alert-state warning";

        alertBox.innerHTML = `
            <i class="bi bi-exclamation-triangle-fill"></i>

            <div>
                <strong>Unusual Pattern Detected</strong>

                <p>
                    The experimental ML model flagged
                    this generated reading.
                </p>
            </div>
        `;

    } else {

        alertBox.className = "alert-state safe";

        alertBox.innerHTML = `
            <i class="bi bi-shield-check"></i>

            <div>
                <strong>No Unusual Pattern Detected</strong>

                <p>
                    The generated reading was not
                    flagged by the model.
                </p>
            </div>
        `;

    }

}


/* ==========================================
   UPDATE HISTORY CHART
========================================== */

function updateHistoryChart() {

    historyChart.data.labels =
        history.labels;

    historyChart.data.datasets[0].data =
        history.heartRate;

    historyChart.data.datasets[1].data =
        history.spo2;

    historyChart.data.datasets[2].data =
        history.systolic;

    historyChart.update("none");

}


/* ==========================================
   START MONITORING
========================================== */

document.getElementById("startBtn").addEventListener("click", () => {

    if (monitoring) return;

    monitoring = true;

    document.getElementById("monitoringStatus").textContent =
        "Running";

    document.getElementById("startBtn").disabled =
        true;

    document.getElementById("stopBtn").disabled =
        false;

    document.getElementById("connectionStatus").textContent =
        "Connecting...";

    // Fetch the first reading immediately
    fetchReading();

    // Generate a new reading every 2 seconds
    timer = setInterval(fetchReading, 2000);

});


/* ==========================================
   STOP MONITORING
========================================== */

document.getElementById("stopBtn").addEventListener("click", () => {

    monitoring = false;

    clearInterval(timer);

    document.getElementById("monitoringStatus").textContent =
        "Stopped";

    document.getElementById("startBtn").disabled =
        false;

    document.getElementById("stopBtn").disabled =
        true;

    document.getElementById("ecgStatus").textContent =
        "Paused";

    document.getElementById("connectionStatus").textContent =
        "Monitoring Paused";

});
