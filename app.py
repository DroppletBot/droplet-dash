from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import psutil
import platform
from datetime import datetime
import socket

app = FastAPI(title="Droplet Dashboard")

@app.get("/api/stats")
def get_stats():
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage("/")
    
    return {
        "timestamp": datetime.now().isoformat(),
        "hostname": socket.gethostname(),
        "platform": platform.system(),
        "cpu": {"percent": cpu, "cores": psutil.cpu_count()},
        "memory": {
            "total_gb": round(mem.total / (1024**3), 2),
            "used_gb": round(mem.used / (1024**3), 2),
            "percent": mem.percent
        },
        "disk": {
            "total_gb": round(disk.total / (1024**3), 2),
            "used_gb": round(disk.used / (1024**3), 2),
            "percent": round(disk.percent, 1)
        }
    }

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """<!DOCTYPE html>
<html>
<head>
    <title>Droplet Dashboard</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            min-height: 100vh; color: #fff; padding: 20px;
        }
        .container { max-width: 800px; margin: 0 auto; }
        h1 { text-align: center; margin-bottom: 30px; font-weight: 300; font-size: 2em; }
        h1 span { color: #00d4ff; }
        .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 20px; }
        .card {
            background: rgba(255,255,255,0.05); border-radius: 16px; padding: 24px;
            backdrop-filter: blur(10px); border: 1px solid rgba(255,255,255,0.1);
            transition: transform 0.2s;
        }
        .card:hover { transform: translateY(-4px); }
        .card h3 { font-size: 0.9em; color: #888; margin-bottom: 12px; text-transform: uppercase; letter-spacing: 1px; }
        .metric { font-size: 2.5em; font-weight: 600; margin-bottom: 8px; }
        .cpu .metric { color: #00d4ff; }
        .memory .metric { color: #ff6b6b; }
        .disk .metric { color: #ffd93d; }
        .bar { height: 8px; background: rgba(255,255,255,0.1); border-radius: 4px; overflow: hidden; }
        .bar-fill { height: 100%; border-radius: 4px; transition: width 0.5s ease; }
        .cpu .bar-fill { background: linear-gradient(90deg, #00d4ff, #0099cc); }
        .memory .bar-fill { background: linear-gradient(90deg, #ff6b6b, #ee5a5a); }
        .disk .bar-fill { background: linear-gradient(90deg, #ffd93d, #ffcc00); }
        .sub { color: #666; font-size: 0.85em; margin-top: 8px; }
        .footer { text-align: center; margin-top: 40px; color: #444; font-size: 0.8em; }
        .live { display: inline-block; width: 8px; height: 8px; background: #00ff88; border-radius: 50%; margin-right: 8px; animation: pulse 2s infinite; }
        @keyframes pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.5; } }
    </style>
</head>
<body>
    <div class="container">
        <h1><span class="live"></span>Droplet <span>Dashboard</span></h1>
        <div class="cards">
            <div class="card cpu">
                <h3>CPU Usage</h3>
                <div class="metric" id="cpu">--</div>
                <div class="bar"><div class="bar-fill" id="cpu-bar"></div></div>
                <div class="sub" id="cpu-info"></div>
            </div>
            <div class="card memory">
                <h3>Memory</h3>
                <div class="metric" id="mem">--</div>
                <div class="bar"><div class="bar-fill" id="mem-bar"></div></div>
                <div class="sub" id="mem-info"></div>
            </div>
            <div class="card disk">
                <h3>Disk</h3>
                <div class="metric" id="disk">--</div>
                <div class="bar"><div class="bar-fill" id="disk-bar"></div></div>
                <div class="sub" id="disk-info"></div>
            </div>
        </div>
        <div class="footer">Built by Claude | Deployed via Coolify</div>
    </div>
    <script>
        async function update() {
            try {
                const r = await fetch("/api/stats");
                const d = await r.json();
                document.getElementById("cpu").textContent = d.cpu.percent + "%";
                document.getElementById("cpu-bar").style.width = d.cpu.percent + "%";
                document.getElementById("cpu-info").textContent = d.cpu.cores + " cores";
                document.getElementById("mem").textContent = d.memory.percent + "%";
                document.getElementById("mem-bar").style.width = d.memory.percent + "%";
                document.getElementById("mem-info").textContent = d.memory.used_gb + " / " + d.memory.total_gb + " GB";
                document.getElementById("disk").textContent = d.disk.percent + "%";
                document.getElementById("disk-bar").style.width = d.disk.percent + "%";
                document.getElementById("disk-info").textContent = d.disk.used_gb + " / " + d.disk.total_gb + " GB";
            } catch(e) { console.error(e); }
        }
        update();
        setInterval(update, 3000);
    </script>
</body>
</html>"""

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
