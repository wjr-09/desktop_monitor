import sqlite3
import time
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "monitor_history.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.executescript("""
        CREATE TABLE IF NOT EXISTS cpu_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            percent REAL,
            freq_current REAL
        );
        CREATE TABLE IF NOT EXISTS memory_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            percent REAL,
            used_gb REAL,
            available_gb REAL
        );
        CREATE TABLE IF NOT EXISTS disk_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            mountpoint TEXT,
            percent REAL,
            used_gb REAL,
            free_gb REAL
        );
        CREATE TABLE IF NOT EXISTS network_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            iface TEXT,
            bytes_sent INTEGER,
            bytes_recv INTEGER,
            speed_sent REAL,
            speed_recv REAL
        );
        CREATE TABLE IF NOT EXISTS gpu_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp REAL NOT NULL,
            gpu_name TEXT,
            load REAL,
            temperature REAL,
            memory_used_mb REAL
        );
        CREATE INDEX IF NOT EXISTS idx_cpu_ts ON cpu_history(timestamp);
        CREATE INDEX IF NOT EXISTS idx_memory_ts ON memory_history(timestamp);
        CREATE INDEX IF NOT EXISTS idx_disk_ts ON disk_history(timestamp);
        CREATE INDEX IF NOT EXISTS idx_network_ts ON network_history(timestamp);
        CREATE INDEX IF NOT EXISTS idx_gpu_ts ON gpu_history(timestamp);
    """)
    conn.commit()
    conn.close()


def save_snapshot(data):
    conn = get_conn()
    c = conn.cursor()
    ts = time.time()

    cpu = data.get("cpu", {})
    if cpu:
        c.execute("INSERT INTO cpu_history (timestamp, percent, freq_current) VALUES (?, ?, ?)",
                  (ts, cpu.get("percent"), cpu.get("freq_current")))

    mem = data.get("memory", {})
    if mem:
        c.execute("INSERT INTO memory_history (timestamp, percent, used_gb, available_gb) VALUES (?, ?, ?, ?)",
                  (ts, mem.get("percent"), mem.get("used_gb"), mem.get("available_gb")))

    disk = data.get("disk", {})
    for part in disk.get("partitions", []):
        c.execute("INSERT INTO disk_history (timestamp, mountpoint, percent, used_gb, free_gb) VALUES (?, ?, ?, ?, ?)",
                  (ts, part.get("mountpoint"), part.get("percent"), part.get("used_gb"), part.get("free_gb")))

    net = data.get("network", {})
    for iface, stats in net.items():
        c.execute("INSERT INTO network_history (timestamp, iface, bytes_sent, bytes_recv, speed_sent, speed_recv) VALUES (?, ?, ?, ?, ?, ?)",
                  (ts, iface, stats.get("bytes_sent"), stats.get("bytes_recv"), stats.get("speed_sent"), stats.get("speed_recv")))

    gpus = data.get("gpu", [])
    for gpu in gpus:
        c.execute("INSERT INTO gpu_history (timestamp, gpu_name, load, temperature, memory_used_mb) VALUES (?, ?, ?, ?, ?)",
                  (ts, gpu.get("name"), gpu.get("load"), gpu.get("temperature"), gpu.get("memory_used_mb")))

    conn.commit()
    conn.close()


def query(metric, start_ts=None, end_ts=None):
    """
    查询历史数据。
    metric: 'cpu' | 'memory' | 'disk' | 'network' | 'gpu'
    返回 (timestamps, values_dict)
    """
    conn = get_conn()
    c = conn.cursor()
    if end_ts is None:
        end_ts = time.time()
    if start_ts is None:
        start_ts = end_ts - 3600  # 默认最近1小时

    if metric == "cpu":
        c.execute("SELECT timestamp, percent, freq_current FROM cpu_history WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp",
                  (start_ts, end_ts))
        rows = c.fetchall()
        conn.close()
        return {"timestamps": [r[0] for r in rows], "percent": [r[1] for r in rows], "freq_current": [r[2] for r in rows]}

    elif metric == "memory":
        c.execute("SELECT timestamp, percent, used_gb, available_gb FROM memory_history WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp",
                  (start_ts, end_ts))
        rows = c.fetchall()
        conn.close()
        return {"timestamps": [r[0] for r in rows], "percent": [r[1] for r in rows], "used_gb": [r[2] for r in rows], "available_gb": [r[3] for r in rows]}

    elif metric == "disk":
        c.execute("SELECT timestamp, mountpoint, percent, used_gb, free_gb FROM disk_history WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp",
                  (start_ts, end_ts))
        rows = c.fetchall()
        conn.close()
        result = {}
        for r in rows:
            mp = r[1]
            if mp not in result:
                result[mp] = {"timestamps": [], "percent": [], "used_gb": [], "free_gb": []}
            result[mp]["timestamps"].append(r[0])
            result[mp]["percent"].append(r[2])
            result[mp]["used_gb"].append(r[3])
            result[mp]["free_gb"].append(r[4])
        return result

    elif metric == "network":
        c.execute("SELECT timestamp, iface, speed_sent, speed_recv FROM network_history WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp",
                  (start_ts, end_ts))
        rows = c.fetchall()
        conn.close()
        result = {}
        for r in rows:
            iface = r[1]
            if iface not in result:
                result[iface] = {"timestamps": [], "speed_sent": [], "speed_recv": []}
            result[iface]["timestamps"].append(r[0])
            result[iface]["speed_sent"].append(r[2])
            result[iface]["speed_recv"].append(r[3])
        return result

    elif metric == "gpu":
        c.execute("SELECT timestamp, gpu_name, load, temperature, memory_used_mb FROM gpu_history WHERE timestamp BETWEEN ? AND ? ORDER BY timestamp",
                  (start_ts, end_ts))
        rows = c.fetchall()
        conn.close()
        result = {}
        for r in rows:
            name = r[1] or "GPU"
            if name not in result:
                result[name] = {"timestamps": [], "load": [], "temperature": [], "memory_used_mb": []}
            result[name]["timestamps"].append(r[0])
            result[name]["load"].append(r[2])
            result[name]["temperature"].append(r[3])
            result[name]["memory_used_mb"].append(r[4])
        return result

    conn.close()
    return {}


def cleanup_old_data(days=7):
    cutoff = time.time() - days * 86400
    conn = get_conn()
    c = conn.cursor()
    for table in ["cpu_history", "memory_history", "disk_history", "network_history", "gpu_history"]:
        c.execute(f"DELETE FROM {table} WHERE timestamp < ?", (cutoff,))
    conn.commit()
    conn.close()
