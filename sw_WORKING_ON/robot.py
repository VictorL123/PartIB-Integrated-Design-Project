from sw_WORKING_ON.config import (LEFT_MOTOR_DIR, LEFT_MOTOR_PWM, RIGHT_MOTOR_DIR, RIGHT_MOTOR_PWM,
                    LEFT_MOTOR_INVERT, RIGHT_MOTOR_INVERT, require)
from sw_WORKING_ON.motors import Motor, Drivetrain
from sw_WORKING_ON.line_sensors import LineSensors
from sw_WORKING_ON.line_follow import LineFollower
from sw_WORKING_ON.lights import Lights
from sw_WORKING_ON.navigation import Route
from sw_WORKING_ON.distance import DistanceSensor
from sw_WORKING_ON.grabber import Grabber

class Robot:
    def __init__(self):
        left = Motor(require("LEFT_MOTOR_DIR", LEFT_MOTOR_DIR),
                     require("LEFT_MOTOR_PWM", LEFT_MOTOR_PWM), LEFT_MOTOR_INVERT)
        right = Motor(require("RIGHT_MOTOR_DIR", RIGHT_MOTOR_DIR),
                      require("RIGHT_MOTOR_PWM", RIGHT_MOTOR_PWM), RIGHT_MOTOR_INVERT)
        self.drive = Drivetrain(left, right)
        self.sensors = LineSensors()
        self.follower = LineFollower(self.drive,self.sensors)
        self.lights = Lights()
        self.navigate = Route()
        self.distance = DistanceSensor()
        self.grabber = Grabber()
