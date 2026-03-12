#!/usr/bin/env python3
"""
monitor_server.py - Servidor HTTP que expone métricas del sistema
Uso: python3 monitor_server.py [puerto]
"""
import json
import time
import os
import psutil
from http.server import HTTPServer, BaseHTTPRequestHandler
from threading import Thread
import sys

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8765

def get_system_data():
    """Recolecta datos del sistema en tiempo real."""
    # CPU por núcleo
    cpu_per_core = psutil.cpu_percent(percpu=True, interval=0.1)
    cpu_total    = psutil.cpu_percent(interval=None)

    # Memoria
    mem = psutil.virtual_memory()

    # Carga del sistema
    try:
        load_avg = list(os.getloadavg())
    except:
        load_avg = [0, 0, 0]

    # Procesos (top 20 por CPU)
    processes = []
    for p in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent',
                                   'status', 'username', 'create_time', 'num_threads']):
        try:
            info = p.info
            info['cpu_percent'] = round(info['cpu_percent'] or 0, 1)
            info['memory_percent'] = round(info['memory_percent'] or 0, 2)
            processes.append(info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    # Ordenar por CPU descendente
    processes.sort(key=lambda x: x['cpu_percent'], reverse=True)
    top_processes = processes[:20]

    return {
        "timestamp": time.time(),
        "cpu": {
            "total": cpu_total,
            "per_core": cpu_per_core,
            "num_cores": len(cpu_per_core),
            "load_avg": load_avg
        },
        "memory": {
            "total_gb": round(mem.total / 1e9, 2),
            "used_gb":  round(mem.used  / 1e9, 2),
            "percent":  mem.percent,
            "available_gb": round(mem.available / 1e9, 2)
        },
        "processes": top_processes,
        "total_processes": len(processes)
    }


class MonitorHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/metrics":
            data = get_system_data()
            body = json.dumps(data).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Content-Length", len(body))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        pass  # Silenciar logs


def main():
    print(f"""
╔══════════════════════════════════════════╗
║      MONITOR SERVER - Linux              ║
╠══════════════════════════════════════════╣
║  Puerto  : {PORT:<30}║
║  Endpoint: http://localhost:{PORT}/metrics  ║
╚══════════════════════════════════════════╝

  Servidor activo. Abre el monitor_dashboard.html
  en tu navegador para ver las métricas en tiempo real.
  Ctrl+C para detener.
    """)
    server = HTTPServer(("0.0.0.0", PORT), MonitorHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Servidor detenido.")


if __name__ == "__main__":
    main()
