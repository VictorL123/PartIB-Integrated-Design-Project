"""line_follow.py - the PD controller. One call = one control step."""
from sw_WORKING_ON.config import *
from utime import sleep_ms, ticks_ms
# from magnet import read_polarity # for testing, just input polarity
# what is a control step? where does the line counting happen? what is drive? can drivetrain accommodate changing one wheel?

class LineFollower:
    def __init__(self, robot, sensors):
        # initialise
        self.drive = robot
        self.sensors = sensors
        self.last_error = 0
        self.integral = 0

    def step(self, base_speed):
        """ gets error, appplies one instance of PID control. 
        Returns True if the line is currently found, False if lost (use this for recovery?)."""
        error = self.sensors.error()
        if error == None:
            self.drive.stop()
            return False
        self.integral = error * DT 
        derivative = (error - self.last_error)/DT
        mdelta = KD * derivative + KP * error + KI * self.integral
        self.drive.drive(base_speed + mdelta, base_speed - mdelta)
        self.last_error = error

        return True

    def stepreverse(self, base_speed):
        # """step as above but in reverse"""
        # error = self.sensors.error()
        # if error == None:
        #     self.drive.stop()
        #     return False
        # self.integral = error * DT 
        # derivative = (error - self.last_error)/DT
        # mdelta = KD * derivative + KP * error + KI * self.integral
        # # TODO: check this works? would then be worth using
        # self.drive.drive(-(base_speed + mdelta), -(base_speed - mdelta))
        # self.last_error = error
        print("don't call this nonsense again!")
        return True

    def reverse(self, base_speed):
        """reverse with no PID control"""
        self.drive.drive(-base_speed, -base_speed)


    def turn(self, direction, spin_speed=SPIN_SPEED, polarity=None, reversing=False):
        """turn left, right or 180 TODO: needs a bit of tidying"""
        print("In turn function")
        if direction == "LEFT":
            duration = TURN_LEFT_90_MS
            print("before going straight")
            
        elif direction == "RIGHT":
            duration = TURN_RIGHT_90_MS
            print("before going straight")
            
        elif direction == "180":
            duration = TURN_180_MS
            direction = "RIGHT"          # a U-turn still needs a side to spin toward
        else:
            print("BROKEN")
            return
        
        # if read_polarity() == None:
        if polarity == None:
            if direction != "180" and reversing == False:
                # self.drive(BASE_SPEED, BASE_SPEED)
                t0 = ticks_ms()
                while ((ticks_ms()-t0) < STRAIGHT_BEFORE_TURN):
                    pass
                print("after going straight")
            elif direction != "180" and reversing == True:
                # self.drive(BASE_SPEED, BASE_SPEED)
                t0 = ticks_ms()
                while ((ticks_ms()-t0) < STRAIGHT_BEFORE_TURN + 200):
                    pass           # TODO: needs calibrating - value is equivalent of thickness of the line
                print("after going straight")
            print("turning")
            self.drive.spin(direction, spin_speed)
            sleep_ms(duration)
            self.drive.stop()                # without this the robot never stops turning
        else:
            if direction != "180":
                t0 = ticks_ms()
                while ((ticks_ms()-t0) < STRAIGHT_BEFORE_HALFSPIN):
                    pass # 0 s straight before turn for now # TODO: calibrate
            print("turning halfspin")
            self.drive.halfspin(direction, spin_speed)
            t0 = ticks_ms()
            while ((ticks_ms()-t0) < HALF_TURN_LEFT_TIME):
                pass
            self.drive.stop() 


    def turn_on_line(self, direction, state, spin_speed=SPIN_SPEED, reversing=False, exit_r_depot=False, at_r_depot=False):
        # Go straight before turn
        # For travel state
        if state != "SEARCH" and state != "GRAB" and state != "APPROACH_PACKAGE" and reversing == True:
            t0 = ticks_ms()
            while ((ticks_ms()-t0) < STRAIGHT_BEFORE_TURN-100):
                self.step(BASE_SPEED)
        elif state != "SEARCH" and state != "GRAB" and state != "APPROACH_PACKAGE" and reversing == False:
                    if at_r_depot == True:
                        t0 = ticks_ms()
                        while ((ticks_ms()-t0) < STRAIGHT_BEFORE_TURN + 100):
                            self.step(BASE_SPEED)
                    else:
                        t0 = ticks_ms()
                        while ((ticks_ms()-t0) < STRAIGHT_BEFORE_TURN):
                            self.step(BASE_SPEED)
                            
        # For when has a box and travelling to depot
        elif state == "GRAB":
            t0 = ticks_ms()
            while ((ticks_ms()-t0) < STRAIGHT_BEFORE_TURN+100):
                self.step(BASE_SPEED)
        elif state == "APPROACH_PACKAGE":
            t0 = ticks_ms()
            while ((ticks_ms()-t0) < STRAIGHT_BEFORE_BAY ):
                self.step(BASE_SPEED)
        elif state == "SEARCH":
            t0 = ticks_ms()
            while ((ticks_ms()-t0) < STRAIGHT_BEFORE_BAY):
                self.step(BASE_SPEED)
        
        # Start a turn
        self.drive.spin(direction,spin_speed)

        # Get off line
        if direction == "LEFT" and exit_r_depot == False:
            t0 = ticks_ms()
            while ((ticks_ms()-t0) < BAY_TURN_L_ON_LINE):
                pass
        if direction == "LEFT" and exit_r_depot == True:
                    t0 = ticks_ms()
                    while ((ticks_ms()-t0) < BAY_TURN_L_ON_LINE-700):
                        pass
        elif direction == "RIGHT":
            t0 = ticks_ms()
            while ((ticks_ms()-t0) < BAY_TURN_R_ON_LINE):
                pass

        while self.sensors.centre_on_line() == False:
            self.drive.spin(direction, spin_speed)
        self.drive.stop()

    def reset(self):
        self.last_error = 0
