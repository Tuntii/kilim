#!/usr/bin/env python3
"""Exercise the demo on an already booted Android emulator via its accessibility tree."""
import argparse
import subprocess
import time
import xml.etree.ElementTree as ET

parser = argparse.ArgumentParser()
parser.add_argument("--serial", required=True)
parser.add_argument("--apk", default="demo/build/outputs/apk/debug/demo-debug.apk")
args = parser.parse_args()

def adb(*arguments):
    return subprocess.check_output(["adb", "-s", args.serial, *arguments], text=True)

def tree():
    adb("shell", "uiautomator", "dump", "/sdcard/kilim-demo-test.xml")
    return ET.fromstring(adb("shell", "cat", "/sdcard/kilim-demo-test.xml"))

def find(description):
    for _ in range(15):
        node = next((n for n in tree().iter("node") if n.get("content-desc") == description), None)
        if node is not None:
            return node
        time.sleep(1)
    raise AssertionError(f"missing accessibility node: {description}")

def tap(description):
    bounds = find(description).get("bounds")
    coords = [int(v) for pair in bounds.strip("[]").split("][") for v in pair.split(",")]
    x = (coords[0] + coords[2]) // 2
    y = (coords[1] + coords[3]) // 2
    adb("shell", "input", "tap", str(x), str(y))

adb("install", "-r", args.apk)
adb("shell", "am", "force-stop", "org.kilim.demo")
adb("shell", "am", "start", "-n", "org.kilim.demo/.MainActivity")
find("Kilim on Android")
find("Count: 0")
tap("Add one")
find("Count: 1")
tap("Reset")
find("Count: 0")
adb("shell", "am", "start", "--activity-single-top", "-n", "org.kilim.demo/.MainActivity",
    "--es", "demo_message", "background")
find("Message: background")
print("Android demo: launch, accessibility, tap, reset and worker message passed")
