#!/bin/bash
# E6: pasang Docker + NVIDIA Container Toolkit untuk MiniZero (Ubuntu 24.04)
set -e
LOG="$(dirname "$0")/install.log"
exec > >(tee -a "$LOG") 2>&1
echo "== E6 instalasi container ($(date)) =="
echo "Skrip ini akan menjalankan (dengan sudo):"
echo "  1. apt install docker.io"
echo "  2. tambah repo NVIDIA Container Toolkit, apt install nvidia-container-toolkit"
echo "  3. nvidia-ctk runtime configure --runtime=docker; restart docker"
echo "  4. tambahkan user $USER ke grup docker (agar docker tanpa sudo)"
read -p "Tekan Enter untuk lanjut, Ctrl+C untuk batal... "
sudo apt-get update
sudo apt-get install -y docker.io curl gpg
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor --yes -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker
sudo usermod -aG docker "$USER"
echo "== Uji GPU di dalam container =="
sudo docker run --rm --gpus all nvidia/cuda:12.9.1-base-ubuntu22.04 nvidia-smi
echo "== SELESAI. Log: $LOG =="
read -p "Tekan Enter untuk menutup jendela."
