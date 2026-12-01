"""navigation.py - WHERE to go, kept separate from HOW to drive.

The route is DATA: for each trip, the list of actions to take at successive junctions.
Fill ROUTES by walking the table and counting junctions on the line.
"""

# assume routes from START will start off in the right direction
# assume routes from depos start in right direction
# if not going upwards, i think we need an extra straight?? start off ON middle line (on junction)
ROUTES = {
    ("START", "rack_L_low"): ["HALFRIGHTTURN", "STRAIGHT", "STRAIGHT"],
    ("START", "rack_R_low"): ["HALFLEFTTURN", "STRAIGHT", "STRAIGHT"], 
    ("START", "rack_L_top"): ["WAIT_LIGHTS", "STRAIGHT_RAMP",], 
    ("START", "rack_R_top"): ["WAIT_LIGHTS", "STRAIGHT_RAMP"],
    ("START", "deposit_L1"): ["HALFRIGHTTURN", "RIGHTTURN"],
    ("START", "deposit_L2"): ["HALFRIGHTTURN", "STRAIGHT", "RIGHTTURN"],
    ("START", "deposit_R1"): ["HALFLEFTTURN", "LEFTTURN"],
    ("START", "deposit_R2"): ["HALFLEFTTURN", "STRAIGHT", "LEFTTURN"],
    ("START", "START"): [], # this should be fine because it's already at a junction

    ("rack_L_low", "deposit_L1"): ["STRAIGHT", "LEFTTURN"], # TODO: need to make sure at end of TOFIRSTBAY isn't at a junction, this doesn't account for that
    ("rack_L_low", "deposit_L2"): ["LEFTTURN"],
    ("rack_L_low", "START"): ["STRAIGHT", "STRAIGHT", "HALFLEFTTURN", "STRAIGHT"],
    ("rack_R_low", "deposit_R1"): ["STRAIGHT", "RIGHTTURN"],
    ("rack_R_low", "deposit_R2"): ["RIGHTTURN"],
    ("rack_R_low", "START"): ["STRAIGHT", "STRAIGHT", "HALFRIGHTTURN", "STRAIGHT"],
    ("rack_L_top", "START"): ["STRAIGHT"], # TODO: where will this finish? we want it to go past outer box line and stop at the centre junction
    ("rack_R_top", "START"): ["STRAIGHT"],

    # is there space for these.. (these will be called if the agv unsuccessfully searches 1 top rack, and decides to search the other top rack next)
    ("rack_R_top", "rack_L_top"): ["ABOUTTURN", "REVERSE"], 
    ("rack_L_top", "rack_R_top"): ["ABOUTTURN", "REVERSE"], 

    # all the routes beginning at deposit will have already been oriented to be in the right direction
    ("deposit_L1", "START"): ["HALFLEFTTURN", "STRAIGHT"],
    ("deposit_L1", "rack_L_low"): ["STRAIGHT"], # TODO: need to check this works
    ("deposit_L2", "START"): ["STRAIGHT", "HALFLEFTTURN", "STRAIGHT"],
    ("deposit_L2", "rack_L_low"): [], # TODO: will this work??? if it does, the other empty ones won't.. need fixing
    ("deposit_R1", "START"): ["HALFRIGHTTURN", "STRAIGHT"],
    ("deposit_R1", "rack_R_low"): ["STRAIGHT"],
    ("deposit_R2", "START"): ["STRAIGHT", "HALFRIGHTTURN", "STRAIGHT"],
    ("deposit_R2", "rack_R_low"): []

    # need to ensure it stops at the end

    
}

class Route:
    def __init__(self):
        self.location = "START" # this is only called when IN the location talked about
        self.lastlocation = "START" # this is only called when deciding what orientation to take at start/ depos
        self.nextlocation = "None" # this is only called for a route split up by "START"
        self._plan = []


    def plan_to(self, destination):
        """This function allows you to specially hardcode a route for testing and can be called by setting destination to LINE_FOLLOWER_TEST in run()"""

        if destination == "LINE_FOLLOWER_TEST": 
        #     Prescribed circuit for line follower
        #     self._plan.extend(ROUTES[(self.location, "rack_R_low")]) # takes to start of left lower rack
        #     self._plan.extend(["STRAIGHT", "STRAIGHT", "ABOUTTURN"])
        #     self._plan.extend(["STRAIGHT", "STRAIGHT","DOWN_RAMP"])
        #     self._plan.extend(["LEFTTURNINTOBAY"]) # back to beginning of L low rack
        #     self._plan.extend(ROUTES[("rack_L_top", "deposit_L1")]) 
        #     self._plan.extend(["LEFTTURNINTODEPOSIT"])
        #     self._plan.extend(ROUTES[("deposit_L1", "START")])
            self._plan.extend(["STOP"])

        else:
            #orientation is variable at "START"
            if self.location == "START":
                # if at start, need extra straight: moved here since not used when halfturning at start
                if self.lastlocation == "START":
                    if destination in ("rack_L_top", "rack_R_top"):
                        pass
                    else:
                        self._plan.extend(["STRAIGHT"])
                        
                if self.lastlocation in ("rack_L_low", "deposit_L1", "deposit_L2"):
                    if destination in ("rack_L_top", "rack_R_top"):
                        print("try to go up")
                        self._plan.extend(["LEFTTURN"]) # cannot be a half, must wait at lights
                    elif destination in ("rack_R_low", "deposit_R1", "deposit_R2"):
                        self._plan.extend(["STRAIGHT"], ["STRAIGHT"])
                        print("right start")

                elif self.lastlocation in ("rack_R_low", "deposit_R1", "deposit_R2"):
                    if destination in ("rack_L_top", "rack_R_top"):
                        print("try to go up")
                        self._plan.extend(["RIGHTTURN"]) # cannot be a half, must wait at lights
                    elif destination in ("rack_L_low", "deposit_L1", "deposit_L2"):
                        self._plan.extend(["STRAIGHT"], ["STRAIGHT"])
                        print("left start")
                
                elif self.lastlocation in ("rack_L_top", "rack_R_top"):
                    if destination in ("rack_L_low", "deposit_L1", "deposit_L2"):
                        print("right start")
                        self._plan.extend(["HALFRIGHTTURN"])

                    elif destination in ("rack_R_low", "deposit_R1", "deposit_R2"):
                        self._plan.extend(["HALFLEFTTURN"])

            # orientation is variable at depos (reversing out)
            if self.location in ("deposit_L1", "deposit_L2"):
                if destination == "rack_L_low":
                    self._plan.extend(["REVERSELEFTTURN"])
                else:
                    self._plan.extend(["REVERSERIGHTTURN"])

            elif self.location in ("deposit_R1", "deposit_R2"):
                if destination == "rack_R_low":
                    self._plan.extend(["REVERSERIGHTTURN"])
                else:
                    self._plan.extend(["REVERSELEFTTURN"])


            # actually adding route to plan
            if (self.location, destination) in ROUTES.keys(): # not all routes are in the dictionary so
                self.nextlocation = "None" # so when arrived == TRUE, have actually arrived
                print(f"planning route to {destination} by {ROUTES[(self.location, destination)]}")
                self._plan.extend(ROUTES[(self.location, destination)])
                # ahead of time -> TODO: this may be buggy, some code may rely on this being the correct current info
                self.lastlocation = self.location
                self.location = destination
            else:
                self.nextlocation = destination # this is used at end of state = "TRAVEL" to check if there's more to go
                print("planning route to START first")
                self._plan.extend(ROUTES[(self.location, "START")])
                # ahead of time
                self.lastlocation = self.location
                self.location = "START"


    def peek_next_move(self):
        """returns move in position 0 of plan"""
        return self._plan[0]

    def next_move(self):
        """popping the first move in plan to get the next move in position 0"""
        self._plan.pop(0)

    def arrived(self):
        """True when the plan is empty."""
        if len(self._plan) == 0:
            return True
        elif len(self._plan) > 0:
            return False

    # these functions are replaced by dictionary "table"
    
    # def packages_remaining(self):
    #     # 0 = not investigated
    #     # 1 = magnetic box present, taken
    #     # 2 = box present, not magnetic
    #     """TODO: track which racks have been emptied."""
    #     #return edited tuple of 4 lists with 0s, 1s, and 2s: updated as bays searched

    # def depos_remaining(self):
    #     """TODO: track which depos have been filled."""