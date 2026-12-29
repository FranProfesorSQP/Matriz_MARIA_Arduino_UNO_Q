from arduino.app_utils import Bridge
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
velocidad_actual = 100

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Panel MARIA - Arduino UNO Q</title>
  <style>
    body {
      background-color: #121212;
      color: #ffffff;
      font-family: 'Segoe UI', system-ui, sans-serif;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      margin: 0;
      padding: 16px;
      box-sizing: border-box;
    }
    .card {
      background-color: #1e1e1e;
      border-radius: 16px;
      padding: 28px;
      width: 100%;
      max-width: 480px;
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
      margin-bottom: 20px;
      text-align: center;
    }
    h1 { color: #00e5ff; margin: 0 0 8px 0; font-size: 2rem; }
    .subtitle { color: #aaaaaa; margin-bottom: 24px; font-size: 0.95rem; }
    .slider-label { margin-bottom: 12px; font-size: 1.05rem; }
    input[type="range"] {
      width: 100%;
      height: 10px;
      border-radius: 5px;
      accent-color: #00e5ff;
      cursor: pointer;
    }
    .brillo-val {
      color: #00e5ff;
      font-size: 2.2rem;
      font-weight: bold;
      margin-top: 14px;
    }
    .card h2 { font-size: 1.15rem; margin: 0 0 18px 0; }
    .stats { display: flex; gap: 16px; justify-content: center; }
    .stat-box {
      background-color: #2a2a2a;
      border-radius: 12px;
      padding: 16px;
      flex: 1;
    }
    .stat-label { color: #aaaaaa; font-size: 0.9rem; margin-bottom: 8px; }
    .stat-val { color: #76ff03; font-size: 1.6rem; font-weight: bold; }
  </style>
</head>
<body>
  <div class="card">
    <h1>✨ Matriz MARIA</h1>
    <div class="subtitle">Refresco automático cada 3 segundos</div>
    <div class="slider-label">Velocidad de desplazamiento (0% = apagado)</div>
    <input type="range" id="brilloSlider" min="0" max="100" value="{{ velocidad }}">
    <div class="brillo-val" id="brilloValor">{{ velocidad }}%</div>
  </div>

  <div class="card">
    <h2>Estado del Arduino UNO Q</h2>
    <div class="stats">
      <div class="stat-box">
        <div class="stat-label">Temperatura CPU</div>
        <div class="stat-val" id="tempVal">-- °C</div>
      </div>
      <div class="stat-box">
        <div class="stat-label">Uso de RAM</div>
        <div class="stat-val" id="ramVal">-- %</div>
      </div>
    </div>
  </div>

  <script>
    const slider = document.getElementById('brilloSlider');
    const brilloValor = document.getElementById('brilloValor');

    slider.addEventListener('input', () => {
      const val = slider.value;
      brilloValor.textContent = val + '%';
      fetch('/brillo', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ valor: Number(val) })
      }).catch(err => console.error(err));
    });

    function actualizarEstado() {
      fetch('/estado')
        .then(res => res.json())
        .then(data => {
          document.getElementById('tempVal').textContent = data.temp + ' °C';
          document.getElementById('ramVal').textContent = data.ram + ' %';
          if (data.brillo !== undefined) {
            slider.value = data.brillo;
            brilloValor.textContent = data.brillo + '%';
          }
        })
        .catch(err => console.error(err));
    }

    actualizarEstado();
    setInterval(actualizarEstado, 3000);
  </script>
</body>
</html>
"""

def obtener_temperatura():
    try:
        with open("/sys/class/thermal/thermal_zone0/temp", "r") as f:
            return round(int(f.read().strip()) / 1000)
    except Exception:
        return "--"

def obtener_uso_ram():
    try:
        with open("/proc/meminfo", "r") as f:
            lines = f.readlines()
        mem = {}
        for line in lines:
            parts = line.split()
            if len(parts) >= 2:
                mem[parts[0].rstrip(":")] = int(parts[1])
        total = mem.get("MemTotal", 1)
        available = mem.get("MemAvailable", 0)
        return round(((total - available) / total) * 100, 1)
    except Exception:
        return "--"

@app.route("/")
def index():
    return render_template_string(HTML_TEMPLATE, velocidad=velocidad_actual)

@app.route("/brillo", methods=["POST"])
def brillo():
    global velocidad_actual
    data = request.get_json()
    velocidad_actual = int(data.get("valor", 100))
    try:
        Bridge.call("set_brillo", velocidad_actual)
    except Exception as e:
        print(f"Error enviando velocidad por Bridge: {e}")
    return jsonify({"ok": True, "brillo": velocidad_actual})

@app.route("/estado")
def estado():
    return jsonify({
        "temp": obtener_temperatura(),
        "ram": obtener_uso_ram(),
        "brillo": velocidad_actual
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)