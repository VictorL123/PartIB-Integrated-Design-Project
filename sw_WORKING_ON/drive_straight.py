from sw_WORKING_ON.robot import Robot
from sw_WORKING_ON.config import BASE_SPEED
from utime import ticks_ms, ticks_diff, sleep_ms

robot = Robot()
while True:
    robot.drive.drive(BASE_SPEED, BASE_SPEED)