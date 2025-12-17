from flask import Flask, render_template, jsonify, Response
import requests
from datetime import datetime

app = Flask(__name__)

def get_temperature():
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            'latitude': 55.7558,
            'longitude': 37.6173,
            'current': 'temperature_2m',  
            'timezone': 'auto', 
            'forecast_days': 1  
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        temp = data['current']['temperature_2m']
        time_str = data['current']['time']
        dt = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
        readable_time = dt.strftime("%H:%M %d.%m.%Y")
        return temp, readable_time, 'open-meteo'
            
    except Exception as e:
        print(f"Ошибка при получении данных: {e}")
        return 0.0, datetime.now().strftime("%H:%M %d.%m.%Y"), 'error'


@app.route("/")
def index():
    temp, time, source = get_temperature()
    error = None 
    if source == "error":
        error = "Ошибка получения данных"
    return render_template("index.html", temp = temp,
                           city = "Moscow", time = time, error = error)

@app.route('/health')
def health():
    """Health check в формате Prometheus metrics"""
    temp, time, source = get_temperature()
    metrics = []
    metrics.append('# HELP app_health Application health status')
    metrics.append('# TYPE app_health gauge')
    metrics.append(f'app_health{{app="weather-app"}} 1')

    # 2. Статус API
    metrics.append('# HELP api_health_status External API health status')
    metrics.append('# TYPE api_health_status gauge')
    api_status = 1 if source != "error" else 0
    metrics.append(f'api_health_status{{api="open-meteo"}} {api_status}')
    metrics.append('# HELP current_temperature Current temperature in Celsius')
    metrics.append('# TYPE current_temperature gauge')
    metrics.append(f'current_temperature{{source="{source}"}} {temp}')

    metrics_text = '\n'.join(metrics)
    return Response(metrics_text, mimetype='text/plain')

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
