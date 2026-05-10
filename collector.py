import psutil
import GPUtil


def collect_cpu():
    """返回 CPU 整体使用率、每核心使用率、频率"""
    cpu_percent = psutil.cpu_percent(interval=0.1)
    per_core = psutil.cpu_percent(interval=0.1, percpu=True)
    freq = psutil.cpu_freq()
    freq_current = round(freq.current, 1) if freq else 0
    freq_max = round(freq.max, 1) if freq and freq.max else 0
    return {
        "percent": cpu_percent,
        "per_core": per_core,
        "core_count": psutil.cpu_count(logical=True),
        "physical_core_count": psutil.cpu_count(logical=False),
        "freq_current": freq_current,
        "freq_max": freq_max,
    }


def collect_memory():
    """返回物理内存和虚拟内存信息"""
    mem = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "total_gb": round(mem.total / (1024**3), 1),
        "used_gb": round(mem.used / (1024**3), 1),
        "available_gb": round(mem.available / (1024**3), 1),
        "percent": mem.percent,
        "swap_total_gb": round(swap.total / (1024**3), 1),
        "swap_used_gb": round(swap.used / (1024**3), 1),
        "swap_percent": swap.percent,
    }


def collect_disk():
    """返回各分区使用率 + IO 计数器"""
    partitions = []
    for part in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(part.mountpoint)
            partitions.append({
                "device": part.device,
                "mountpoint": part.mountpoint,
                "fstype": part.fstype,
                "total_gb": round(usage.total / (1024**3), 1),
                "used_gb": round(usage.used / (1024**3), 1),
                "free_gb": round(usage.free / (1024**3), 1),
                "percent": usage.percent,
            })
        except (PermissionError, OSError):
            pass

    io = psutil.disk_io_counters()
    if io:
        io_info = {
            "read_bytes": io.read_bytes,
            "write_bytes": io.write_bytes,
            "read_count": io.read_count,
            "write_count": io.write_count,
        }
    else:
        io_info = {}

    return {"partitions": partitions, "io": io_info}


_prev_net_io = None


def collect_network():
    """返回各网卡收发速率和累计字节"""
    global _prev_net_io
    net_io = psutil.net_io_counters(pernic=True)
    result = {}
    for name, stats in net_io.items():
        entry = {
            "bytes_sent": stats.bytes_sent,
            "bytes_recv": stats.bytes_recv,
            "packets_sent": stats.packets_sent,
            "packets_recv": stats.packets_recv,
            "speed_sent": 0,
            "speed_recv": 0,
        }
        if _prev_net_io and name in _prev_net_io:
            prev = _prev_net_io[name]
            entry["speed_sent"] = stats.bytes_sent - prev.bytes_sent
            entry["speed_recv"] = stats.bytes_recv - prev.bytes_recv
        result[name] = entry
    _prev_net_io = net_io
    return result


def collect_gpu():
    """返回 GPU 使用率、温度、显存信息"""
    try:
        gpus = GPUtil.getGPUs()
    except Exception:
        return []
    gpu_list = []
    for gpu in gpus:
        gpu_list.append({
            "name": gpu.name,
            "load": round(gpu.load * 100, 1),
            "temperature": gpu.temperature,
            "memory_total_mb": gpu.memoryTotal,
            "memory_used_mb": gpu.memoryUsed,
            "memory_percent": round(gpu.memoryUtil * 100, 1) if gpu.memoryUtil else 0,
            "fan_speed": gpu.fanSpeed if hasattr(gpu, 'fanSpeed') else None,
        })
    return gpu_list


def collect_temperature():
    """返回 CPU 及其他硬件温度"""
    temps = {}
    try:
        sensors = psutil.sensors_temperatures()
        for name, entries in sensors.items():
            temps[name] = [{"label": e.label, "current": e.current, "high": e.high, "critical": e.critical} for e in entries]
    except Exception:
        pass
    return temps


def collect_processes(top_n=50):
    """返回按 CPU 排序的 top N 进程列表"""
    procs = []
    for p in psutil.process_iter(["pid", "name", "cpu_percent", "memory_percent", "memory_info"]):
        try:
            info = p.info
            mem_mb = round(info["memory_info"].rss / (1024**2), 1) if info["memory_info"] else 0
            procs.append({
                "pid": info["pid"],
                "name": info["name"],
                "cpu_percent": info["cpu_percent"] or 0,
                "memory_percent": round(info["memory_percent"] or 0, 1),
                "memory_mb": mem_mb,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    procs.sort(key=lambda x: x["cpu_percent"], reverse=True)
    return procs[:top_n]


def collect_all():
    """一次性采集所有指标"""
    return {
        "cpu": collect_cpu(),
        "memory": collect_memory(),
        "disk": collect_disk(),
        "network": collect_network(),
        "gpu": collect_gpu(),
        "temperature": collect_temperature(),
        "processes": collect_processes(),
    }
