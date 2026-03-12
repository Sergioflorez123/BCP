#!/usr/bin/env python3
"""
cpu_stress.py - Estresor de CPU para Linux
Uso: python3 cpu_stress.py [núcleos] [segundos]
"""
import multiprocessing
import time
import sys
import os

def burn_cpu(core_id, duration):
    """Quema CPU en un núcleo específico."""
    print(f"[Core {core_id}] PID {os.getpid()} - Iniciando estrés por {duration}s")
    end_time = time.time() + duration
    while time.time() < end_time:
        # Operación matemática intensiva
        x = 0
        for i in range(100000):
            x += i * i * 3.14159265358979
    print(f"[Core {core_id}] PID {os.getpid()} - Estrés completado")

def main():
    num_cores = int(sys.argv[1]) if len(sys.argv) > 1 else multiprocessing.cpu_count()
    duration  = int(sys.argv[2]) if len(sys.argv) > 2 else 30

    total_cores = multiprocessing.cpu_count()
    num_cores   = min(num_cores, total_cores)

    print(f"""
╔══════════════════════════════════════════╗
║         CPU STRESS TOOL - Linux          ║
╠══════════════════════════════════════════╣
║  Núcleos totales  : {total_cores:<21}║
║  Núcleos a usar   : {num_cores:<21}║
║  Duración         : {duration:<18}seg  ║
║  PID principal    : {os.getpid():<21}║
╚══════════════════════════════════════════╝
    """)

    processes = []
    for i in range(num_cores):
        p = multiprocessing.Process(target=burn_cpu, args=(i, duration))
        p.start()
        processes.append(p)
        print(f"  → Worker {i} lanzado con PID {p.pid}")

    print(f"\n  Monitoreando... (Ctrl+C para detener)\n")

    try:
        for p in processes:
            p.join()
    except KeyboardInterrupt:
        print("\n  Deteniendo workers...")
        for p in processes:
            p.terminate()
        print("  ¡Estrés detenido!")

if __name__ == "__main__":
    main()
