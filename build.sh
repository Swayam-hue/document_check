#!/usr/bin/env bash
# exit on error
set -o errexit

echo "--- Starting build script ---"

# Re-adding 'sudo' as the build environment requires elevated
# permissions to run apt-get and install system packages.
sudo apt-get update
sudo apt-get install -y tesseract-ocr poppler-utils

echo "--- Tesseract and Poppler installation complete ---"