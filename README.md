# Bracket Robot ROS Node

This project was for a little robot I built named Bracket.  Bracket ran on a Raspberry Pi 4 running Ubuntu 22.04, could speak through some small speakers, had a webcam camera and was driven by two continuous servo motors.  I have never built a robot before, so this was my first attempt at it.  Screenshots of the CAD files are in the images folder.

Bracket's job was simple: to make it through a very simple maze using only an ultrasonic ping sensor, basic object detection from posted "landmarks" and a local LLM.  This is a lot to ask of a Raspberry Pi 4, so object detection and hosting of the LLM was handled by a host computer running [a controller node](https://github.com/Victor-Lockwood/Bracket-Controller-ROS-Node).

Bracket itself had very simple tasks.  It published pings, spoke to the user if the maze wasn't yet started, and executed predefined movement commands received from the controller node.  Its camera stream was published separately.

In the end, Bracket wasn't very good at its task.  The LLM would often get confused, would take wrong turns even when explicitly told what to do at a specific landmark, and took 10 minutes between generating instructions.  But, in the end, through a miracle, Bracket made it to the end of the maze, saving my demo grade.

Claude was used to diagnose various system configuration errors on the Raspberry Pi.

## Requirements
This node was tested using ROS 2 Humble on Ubuntu 22.04.  It requires the GPIO Zero and Adafruit Servokit libraries.