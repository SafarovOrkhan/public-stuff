from flask import Flask , jsonify , request
from flask import render_template
import socket
import random
import json
import requests

def get_status():
    fqdn = socket.getfqdn()
    hostname = socket.gethostname()

    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    ip_address = s.getsockname()[0]
    s.close()

    status = None

    random_number = random.randint(0,1)
    if random_number == 1 :
        status = "Healthy"
    else:
        status = "Degraded"

    data = {
        'FQDN': fqdn,
        'IP_address': hostname,
        'Hostname': ip_address,
        'random_status': status
    }
    return data

app = Flask(__name__,static_folder="static_files", static_url_path='')

@app.route('/api/status')
def status_response():
    response = get_status()
    return response

@app.route("/api/weather", methods=["POST"])
def weather():
    data = request.get_json()
    city = data["city"]
    response = requests.get(f"http://wttr.in/{city}?format=j1")
    result = response.json()
    current = result["current_condition"][0]
    nearest = result["nearest_area"][0]
    return jsonify({
        "city": city,
        "nearest_area": nearest["areaName"][0]["value"],
        "temp_c": current["temp_C"],
        "feels_like_c": current["FeelsLikeC"],
        "description": current["weatherDesc"][0]["value"],
        "humidity": current["humidity"]
    })

@app.route('/health')
def resturn_fake_health():
    return {'health_status':'healthy'}


@app.route('/static')
def send_report():
    # Using request args for path will expose you to directory traversal attacks
    return app.send_static_file('index.html')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
