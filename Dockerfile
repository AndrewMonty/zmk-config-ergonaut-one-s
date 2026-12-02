FROM zmkfirmware/zmk-dev-arm:3.5

COPY scripts/build-firmware.py /usr/local/bin/build-firmware.py

WORKDIR /workspace
ENTRYPOINT ["python3", "/usr/local/bin/build-firmware.py"]
