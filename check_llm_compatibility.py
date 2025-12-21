"""
System Configuration Checker for LLM Compatibility
This script checks if your system can run various LLM models efficiently
"""

import platform
import psutil
import subprocess
import json
from datetime import datetime

def get_size(bytes):
    """Convert bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes < 1024.0:
            return f"{bytes:.2f} {unit}"
        bytes /= 1024.0

def check_gpu():
    """Check for NVIDIA GPU using nvidia-smi"""
    gpu_info = {"available": False, "details": []}

    try:
        result = subprocess.run(['nvidia-smi', '--query-gpu=name,memory.total,memory.free',
                               '--format=csv,noheader,nounits'],
                              capture_output=True, text=True, shell=True)
        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            for line in lines:
                parts = line.split(', ')
                if len(parts) >= 3:
                    gpu_info["available"] = True
                    gpu_info["details"].append({
                        "name": parts[0],
                        "total_memory": f"{parts[1]} MB",
                        "free_memory": f"{parts[2]} MB"
                    })
    except:
        # Try Windows WMIC command as fallback
        try:
            result = subprocess.run(['wmic', 'path', 'win32_VideoController', 'get', 'name,AdapterRAM'],
                                  capture_output=True, text=True, shell=True)
            lines = result.stdout.strip().split('\n')
            for line in lines[1:]:  # Skip header
                if line.strip() and ('NVIDIA' in line or 'AMD' in line or 'Intel' in line):
                    gpu_info["available"] = True
                    gpu_info["details"].append({"name": line.strip()})
        except:
            pass

    return gpu_info

def check_system():
    """Gather system information"""
    print("=" * 60)
    print("SYSTEM CONFIGURATION CHECK FOR LLM COMPATIBILITY")
    print("=" * 60)
    print(f"Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    # OS Information
    print("\n[OPERATING SYSTEM]")
    print(f"  * OS: {platform.system()} {platform.release()}")
    print(f"  * Version: {platform.version()}")
    print(f"  * Architecture: {platform.machine()}")

    # CPU Information
    print("\n[CPU INFORMATION]")
    print(f"  * Processor: {platform.processor()}")
    print(f"  * Physical Cores: {psutil.cpu_count(logical=False)}")
    print(f"  * Total Cores (with HT): {psutil.cpu_count(logical=True)}")
    try:
        cpu_freq = psutil.cpu_freq()
        if cpu_freq:
            print(f"  * Max Frequency: {cpu_freq.max:.2f} MHz")
            print(f"  * Current Frequency: {cpu_freq.current:.2f} MHz")
    except:
        pass

    # Memory Information
    print("\n[MEMORY (RAM)]")
    svmem = psutil.virtual_memory()
    print(f"  * Total RAM: {get_size(svmem.total)}")
    print(f"  * Available RAM: {get_size(svmem.available)}")
    print(f"  * Used RAM: {get_size(svmem.used)} ({svmem.percent}%)")

    # GPU Information
    print("\n[GPU INFORMATION]")
    gpu_info = check_gpu()
    if gpu_info["available"]:
        for i, gpu in enumerate(gpu_info["details"]):
            print(f"  GPU {i+1}:")
            for key, value in gpu.items():
                print(f"    * {key.replace('_', ' ').title()}: {value}")
    else:
        print("  * No NVIDIA GPU detected (CPU inference will be used)")
        print("  * Note: LLMs will run slower without GPU acceleration")

    # Storage Information
    print("\n[STORAGE]")
    target_path = r"G:\OneDrive - ジェイ・フェニックス・リサーチ株式会社\ドキュメント\4000_営業資料\LSS\ranking\LLM"
    try:
        usage = psutil.disk_usage('G:\\')
        print(f"  * Drive G: Total: {get_size(usage.total)}")
        print(f"  * Drive G: Free: {get_size(usage.free)}")
        print(f"  * Drive G: Used: {get_size(usage.used)} ({usage.percent}%)")
    except:
        print("  * Could not access drive G:")

    # LLM Compatibility Assessment
    print("\n" + "=" * 60)
    print("LLM COMPATIBILITY ASSESSMENT:")
    print("=" * 60)

    ram_gb = svmem.total / (1024**3)
    has_gpu = gpu_info["available"]

    recommendations = []

    # Small Models (1-3B parameters)
    print("\n[SMALL MODELS (1-3B parameters)]")
    if ram_gb >= 4:
        print("  * Phi-3 Mini (3.8B): [OK] Can Run")
        print("  * Llama 3.2 1B: [OK] Can Run")
        print("  * Qwen 2.5 1.5B: [OK] Can Run")
        recommendations.append("Small models (1-3B)")
    else:
        print("  * [WARNING] Limited RAM - may struggle with small models")

    # Medium Models (7B parameters)
    print("\n[MEDIUM MODELS (7B parameters)]")
    if ram_gb >= 8:
        print("  * Llama 3.2 3B: [OK] Can Run")
        print("  * Mistral 7B: [OK] Can Run (quantized)")
        print("  * Qwen 2.5 7B: [OK] Can Run (quantized)")
        if ram_gb >= 16:
            print("  * Performance: [GOOD] (sufficient RAM)")
            recommendations.append("Medium models (7B)")
        else:
            print("  * Performance: [ACCEPTABLE] (consider closing other apps)")
    else:
        print("  * [ERROR] Insufficient RAM for 7B models")

    # Large Models (13B+ parameters)
    print("\n[LARGE MODELS (13B+ parameters)]")
    if ram_gb >= 16:
        print("  * Llama 2 13B: [WARNING] Can Run (quantized, may be slow)")
        if ram_gb >= 32:
            print("  * Performance: [GOOD]")
            recommendations.append("Large models (13B)")
        else:
            print("  * Performance: [LIMITED]")
    else:
        print("  * [ERROR] Insufficient RAM for 13B+ models")

    # GPU Acceleration
    print("\n[ACCELERATION]")
    if has_gpu:
        print("  * GPU Acceleration: [AVAILABLE] (faster inference)")
        print("  * Recommended: Use CUDA-enabled versions")
    else:
        print("  * GPU Acceleration: [NOT AVAILABLE]")
        print("  * CPU Inference: Will work but slower")
        print("  * Tip: Consider models optimized for CPU (Phi-3, Qwen)")

    # Final Recommendations
    print("\n" + "=" * 60)
    print("RECOMMENDATIONS FOR YOUR SYSTEM:")
    print("=" * 60)

    if ram_gb >= 16 and has_gpu:
        print("[OPTIMAL SETUP DETECTED]")
        print("  * You can run most consumer LLMs efficiently")
        print("  * Recommended models:")
        print("    - Llama 3.2 3B (fast, versatile)")
        print("    - Mistral 7B (excellent performance)")
        print("    - Qwen 2.5 7B (great for Japanese)")
    elif ram_gb >= 8:
        print("[GOOD SETUP]")
        print("  * You can run small to medium models")
        print("  * Recommended models:")
        print("    - Phi-3 Mini (efficient)")
        print("    - Llama 3.2 1B/3B (balanced)")
        print("    - Qwen 2.5 3B (multilingual)")
    else:
        print("[LIMITED SETUP]")
        print("  * Stick to small, quantized models")
        print("  * Consider upgrading RAM for better performance")

    # Ollama specific settings
    print("\n[OLLAMA OPTIMIZATION TIPS]")
    print(f"  * Set thread count: set OLLAMA_NUM_THREADS={psutil.cpu_count(logical=False)}")
    if has_gpu:
        print("  * Enable GPU: Ollama will auto-detect")
    else:
        print("  * CPU optimization: set OLLAMA_NOAVX2=1 (if old CPU)")
    print(f"  * Memory limit: set OLLAMA_MAX_LOADED_MODELS=1")

    print("\n" + "=" * 60)
    print("Run 'python check_llm_compatibility.py' anytime to recheck")
    print("=" * 60)

if __name__ == "__main__":
    check_system()