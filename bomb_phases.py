#################################
# CSC 102 Defuse the Bomb Project
# GUI and Phase class definitions
# Team: DISNEY DEFUSERS
#################################

# import the configs
from bomb_configs import *
# other imports
from tkinter import *
import tkinter
from threading import Thread
from time import sleep
import os
import sys
from time import sleep, time

#########
# classes
#########
# the LCD display GUI
class Lcd(Frame):
    def __init__(self, window):
        super().__init__(window, bg="light blue")
        # make the GUI fullscreen
        window.attributes("-fullscreen", True)
        # we need to know about the timer (7-segment display) to be able to pause/unpause it
        self._timer = None
        # we need to know about the pushbutton to turn off its LED when the program exits
        self._button = None
        # setup the initial "boot" GUI
        self.setupBoot()

    # sets up the LCD "boot" GUI
    def setupBoot(self):
        # set column weights
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=2)
        self.columnconfigure(2, weight=1)
        # the scrolling informative "boot" text
        self._lscroll = Label(self, bg="light blue", fg="blue", font=("Courier New", 14), text="", justify=LEFT)
        self._lscroll.grid(row=0, column=0, columnspan=3, sticky=W)
        self.pack(fill=BOTH, expand=True)

    # sets up the LCD GUI
    def setup(self):
        if (INTRODUCTION):
            self._introText = Label(self, text = "Welcome to the BOMB DEFUSION")
            self._introText.grid(row=1, column=0, columnspan=3, sticky=W)
            self._startButton = tkinter.Button(self, bg="red", fg="black", font=("Courier New", 18), text="START", anchor=CENTER, command=self.start)
            self._startButton.grid(row=6, column=0, pady=40)
            
    def start(self):
        INTRODUCTION = False
        self._introText.destroy()
        self._startButton.destroy()
        # the timer
        self._ltimer = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Time left: ")
        self._ltimer.grid(row=1, column=0, columnspan=3, sticky=W)
        # the keypad passphrase
        self._lkeypad = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Frozen: waiting", wraplength=700, justify=LEFT)
        self._lkeypad.grid(row=2, column=0, columnspan=3, sticky=W)
        #the keypad passphrase 2 - added
        self._lkeypad2 = Label(self, bg="light blue", fg="blue", font= ("Courier New", 18), text= "Toy Story: waiting", wraplength=700, justify=LEFT)
        self._lkeypad2.grid(row=3, column=0, columnspan= 3, sticky=W)
        # the jumper wires status
        self._lwires = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Wires phase: ")
        self._lwires.grid(row=4, column=0, columnspan=3, sticky=W)
        # the pushbutton status
        self._lbutton = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Button phase: ")
        self._lbutton.grid(row=5, column=0, columnspan=3, sticky=W)
        # the toggle switches status
        self._ltoggles = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Toggles phase: ", wraplength=850, justify=LEFT)
        self._ltoggles.grid(row=6, column=0, columnspan=2, sticky=W)
        # the strikes left
        self._lstrikes = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Strikes left: ")
        self._lstrikes.grid(row=5, column=2, sticky=W)
        # The full keyboard types into this answer box.
        self._answer = Entry(self, font=("Courier New", 18), width=30, state=DISABLED)
        self._answer.grid(row=7, column=0, columnspan=3, sticky=W)
        self._feedback = Label(self, bg="light blue", fg="blue", font=("Courier New", 14), text="", wraplength=700, justify=LEFT)
        self._feedback.grid(row=8, column=0, columnspan=3, sticky=W)
        if (SHOW_BUTTONS):
            # the pause button (pauses the timer)
            self._bpause = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Pause", anchor=CENTER, command=self.pause)
            self._bpause.grid(row=9, column=0, pady=40)
            # the quit button
            self._bquit = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Quit", anchor=CENTER, command=self.quit)
            self._bquit.grid(row=9, column=2, pady=40)

    # lets us pause/unpause the timer (7-segment display)
    def setTimer(self, timer):
        self._timer = timer

    # lets us turn off the pushbutton's RGB LED
    def setButton(self, button):
        self._button = button

    # pauses the timer
    def pause(self):
        if (RPi):
            self._timer.pause()

    # setup the conclusion GUI (explosion/defusion)
    def conclusion(self, success=False):
        # destroy/clear widgets that are no longer needed
        self._lscroll["text"] = ""
        self._ltimer.destroy()
        self._lkeypad.destroy()
        self._lkeypad2.destroy()
        self._answer.destroy()
        self._feedback.destroy()
        self._lwires.destroy()
        self._lbutton.destroy()
        self._ltoggles.destroy()
        self._lstrikes.destroy()
        if (SHOW_BUTTONS):
            self._bpause.destroy()
            self._bquit.destroy()

        # reconfigure the GUI
        # the retry button
        self._bretry = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Retry", anchor=CENTER, command=self.retry)
        self._bretry.grid(row=1, column=0, pady=40)
        # the quit button
        self._bquit = tkinter.Button(self, bg="red", fg="white", font=("Courier New", 18), text="Quit", anchor=CENTER, command=self.quit)
        self._bquit.grid(row=1, column=2, pady=40)

    # re-attempts the bomb (after an explosion or a successful defusion)
    def retry(self):
        # re-launch the program (and exit this one)
        os.execv(sys.executable, ["python3"] + [sys.argv[0]])
        exit(0)

    # quits the GUI, resetting some components
    def quit(self):
        if (RPi):
            # turn off the 7-segment display
            self._timer._running = False
            self._timer._component.blink_rate = 0
            self._timer._component.fill(0)
            # turn off the pushbutton's LED
            for pin in self._button._rgb:
                pin.value = True
        # exit the application
        exit(0)

# template (superclass) for various bomb components/phases
class PhaseThread(Thread):
    def __init__(self, name, component=None, target=None):
        super().__init__(name=name, daemon=True)
        # phases have an electronic component (which usually represents the GPIO pins)
        self._component = component
        # phases have a target value (e.g., a specific combination on the keypad, the proper jumper wires to "cut", etc)
        self._target = target
        # phases can be successfully defused
        self._defused = False
        # phases can be failed (which result in a strike)
        self._failed = False
        # phases have a value (e.g., a pushbutton can be True/Pressed or False/Released, several jumper wires can be "cut"/False, etc)
        self._value = None
        # phase threads are either running or not
        self._running = False

# the timer phase- alexa update
class Timer(PhaseThread):
    def __init__(self, component, initial_value, name="Timer"):
        super().__init__(name, component)
        # the default value is the specified initial value
        self._value = initial_value
        # is the timer paused?
        self._paused = False
        # initialize the timer's minutes/seconds representation
        self._min = ""
        self._sec = ""
        # by default, each tick is 1 second
        self._interval = 1

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            if (not self._paused):
                # update the timer and display its value on the 7-segment display
                self._update()
                self._component.print(str(self))
                # wait 1s (default) and continue
                sleep(self._interval)
                # the timer has expired -> phase failed (explode)
                if (self._value == 0):
                    self._running = False
                self._value -= 1
            else:
                sleep(0.1)

    # updates the timer (only internally called)
    def _update(self):
        self._min = f"{self._value // 60}".zfill(2)
        self._sec = f"{self._value % 60}".zfill(2)

    # pauses and unpauses the timer
    def pause(self):
        # toggle the paused state
        self._paused = not self._paused
        # blink the 7-segment display when paused
        self._component.blink_rate = (2 if self._paused else 0)

    # returns the timer as a string (mm:ss)
    def __str__(self):
        return f"{self._min}:{self._sec}"

# the keypad phase
class Keypad(PhaseThread):
    def __init__(self, component, target, name="Keypad"):
        super().__init__(name, component, target)
        # the default value is an empty string
        self._value = ""

    # runs the thread
    def run(self):
        self._running = True
        while (self._running):
            # process keys when keypad key(s) are pressed
            if (self._component.pressed_keys):
                # debounce
                while (self._component.pressed_keys):
                    try:
                        # just grab the first key pressed if more than one were pressed
                        key = self._component.pressed_keys[0]
                    except:
                        key = ""
                    sleep(0.1)
                # log the key
                self._value += str(key)
                # the combination is correct -> phase defused
                if (self._value == self._target):
                    self._defused = True
                # the combination is incorrect -> phase failed (strike)
                elif (self._value != self._target[0:len(self._value)]):
                    self._failed = True
            sleep(0.1)

    # returns the keypad combination as a string
    def __str__(self):
        if (self._defused):
            return "DEFUSED"
        else:
            return self._value

# Checks typed answers for one keyboard round.
class KeyboardRound:
    def __init__(self, questions):
        self._questions = questions
        self._question_number = 0
        self._defused = False

    # Gets the next question to show on the screen.
    def get_prompt(self):
        if self._defused:
            return "Complete"
        return self._questions[self._question_number][0]

    # Ignores capitals and extra spaces when checking an answer.
    def submit(self, answer):
        answer = " ".join(answer.lower().split())
        if self._defused or answer == "":
            return None
        correct_answer = self._questions[self._question_number][1]
        if answer != correct_answer:
            return False
        self._question_number += 1
        if self._question_number == len(self._questions):
            self._defused = True
        return True

# the jumper wires phase
class Wires(PhaseThread):
    def __init__(self, component, target, name="Wires"):
        super().__init__(name, component, target)

    # runs the thread
    def run(self):
        # TODO
        pass

    # returns the jumper wires state as a string
    def __str__(self):
        if (self._defused):
            return "DEFUSED"
        else:
            # TODO
            pass

# the pushbutton phase
class Button(PhaseThread):
    def __init__(self, component_state, component_rgb,  answers, name="Button"):
        super().__init__(name, component_state, answers)
        self._rbg = component_rbg
        self._answers = answers
        self._questions = 0
        self._score = 0
        self._press_count = 0
        self._last_state = False
        self._deadline = 0
        self._finished = False

    # runs the thread
    def run(self):
        self._running = True
        # set the RGB LED color
        self._rgb[0].value = True
        self._rgb[1].value = True
        self._rgb[2].value = True
        while (self._running) and not self._finished:
            current_state = self._component.value
            
            #detect a new press
            if current_state and not self._last_state:
                if self._press_count == 0:
                    self._press_count = 1
                    self._deadline = time() + 0.5
                elif self._press_count == 1 and time() <= self.deadline:
                    self._press_count = 2
                    
            #wait until the button is released
            if not current_state and self._last_state:
                #if there were 2 presses, checl the answer
                if self._press_count == 2:
                    self.check_answer()
            
            #if the player pressed once and did not press again, count it as 1 press after 0.5 seconds
            if self._press_count == 1 and time () > self._deadline:
                self.check_answer()
            
            self_last_state = current_state
            
            sleep(0.02)
            
    def check_answer(self):
        # true = 1 press, false = 2 presses
        if self._press_count == 1:
            answer = True
        else:
            answer = False
        #check answer
        if answer == self._answer[self._question]:
            self._score +=1
        
        if self_question == 5:
            self._finished = True
            
            if self._score >= 4:
                self._defused = True
            else:
                self._failed = True

    # returns the pushbutton's state as a string
    def __str__(self):
        if (self._defused):
            return f"DEFUSED ({self._score}/5)"
        elif self._finished:
            return f"FAILED ({self._score}/5"
        else:
            return f"Right answers: {self._score}"

# the toggle switches phase
class Toggles(PhaseThread):
    def __init__(self, component, target, name="Toggles"):
        super().__init__(name, component, target)
        
        #keeps track of which question the player is answering
        self._question_number = 0
        self._wait_for_reset= False
        self._last_result= " "
        self._advance_pending = False
        
    # runs the thread
    def run(self):
        self._running = True

        while self._running and not self._defused:
            #read state of all foru switches
            self._value = [pin.value for pin in self._compenent]
            #check if all switches are off
            all_off = not any(self._value)
            
            #allow another attempt after all switches are off
            if all_off and self._wait_for_reset:
                wait_for_reset= False
                self._last_result= " "
                
                #move to next question after a correct answer
                if self._advance_pending:
                    self._question_number +=1
                    self._advance_pending= False
                    
                    #all 5 questions answered
                    if self._question_number == len(self._target):
                        self._defused = True
                
            #check a new selection
            elif not all_off and not self._wait_for_reset:
                    
                question, correct_answer = self._target[self._question_number]
                    
                correct_position= ord(correct_answer)- ord("A")
                    
                expected= [ i== correct_position for i in range(4)]
                    
                if self._value == expected :
                    self._last_result = "Correct! Turn all switches OFF to move forward."
                    self._advance_pending= True
                        
                else:
                    self._last_result= "Incorrect! 5 seconds have been deducted from your time. Reset the toggles."
                    self._failed= True
                    
                self._wait_for_reset = True
                        
            sleep(0.1)
            

    # returns the toggle switches state as a string
    def __str__(self):
        if (self._defused):
            return "DEFUSED"
        
        question = self._target[self._question_number][0]
        
        if self._waiting_for_reset:
            return(
                    f"Question {self._question_number +1}/5: "
                    f"{question}\n{self._last_result}"
            )
       #display current question
        return(
                f"Question {self._question_number +1}/5: "
                f"{question}"
        )
