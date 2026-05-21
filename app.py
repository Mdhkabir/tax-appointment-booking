import os
import requests
from flask import Flask, render_template, request

app = Flask(__name__)

# Use environment variable in production.
# Render will set this value.
N8N_WEBHOOK_URL = os.getenv(
    "N8N_WEBHOOK_URL",
    "https://n8n.goaiagentic.com/webhook/tax-appointment-booking"
)


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/book-appointment", methods=["POST"])
def book_appointment():
    payload = {
        "full_name": request.form.get("full_name", "").strip(),
        "email": request.form.get("email", "").strip(),
        "phone": request.form.get("phone", "").strip(),
        "service_type": request.form.get("service_type", "").strip(),
        "appointment_date": request.form.get("appointment_date", "").strip(),
        "appointment_time": request.form.get("appointment_time", "").strip(),
        "notes": request.form.get("notes", "").strip()
    }

    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json=payload,
            timeout=20
        )

        try:
            result = response.json()
        except Exception:
            result = {
                "success": response.ok,
                "message": response.text
            }

        if not response.ok or result.get("success") is False:
            return render_template(
                "result.html",
                success=False,
                message=result.get("message", "Appointment failed."),
                errors=result.get("errors", [])
            )

        return render_template(
            "result.html",
            success=True,
            message=result.get("message", "Appointment booked successfully."),
            errors=[]
        )

    except requests.exceptions.Timeout:
        return render_template(
            "result.html",
            success=False,
            message="The booking system is taking too long. Please try again.",
            errors=[]
        )

    except requests.exceptions.RequestException as e:
        return render_template(
            "result.html",
            success=False,
            message="Unable to connect to booking system.",
            errors=[str(e)]
        )


if __name__ == "__main__":
    app.run(debug=True)
