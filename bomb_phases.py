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
from time import sleep, monotonic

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
        # Set up the two sides of the screen
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=0)
        self.columnconfigure(2, weight=1)
        # the timer
        self._ltimer = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Time left: ")
        self._ltimer.grid(row=1, column=0, columnspan=3, sticky=W)
        # the keypad passphrase
        self._lkeypad = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Frozen: waiting", wraplength=700, justify=LEFT)
        self._lkeypad.grid(row=2, column=0, columnspan=3, sticky=W)
        # Frozen question (purple)
        self._lfrozen_question = Label(self, bg="light blue", fg="purple",
                                       font=("Courier New", 14),
                                       text="", wraplength=500, justify=LEFT)
        self._lfrozen_question.grid(row=3, column=0, columnspan=3, sticky=W)
        #the keypad passphrase 2 - added
        self._lkeypad2 = Label(self, bg="light blue", fg="blue", font= ("Courier New", 18), text= "Toy Story: waiting", wraplength=700, justify=LEFT)
        self._lkeypad2.grid(row=8, column=0, columnspan= 3, sticky=W)
        # Toy Story question (purple)
        self._ltoystory_question = Label(self, bg="light blue", fg="purple",
                                         font=("Courier New", 14),
                                         text="", wraplength=500, justify=LEFT)
        self._ltoystory_question.grid(row=9, column=0, columnspan=3, sticky=W)
        # the jumper wires status
        self._lwires = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Wires phase: waiting", wraplength=500, justify="left", anchor="w")
        self._lwires.grid(row=10, column=0, columnspan=3, sticky=W)
        # the pushbutton status
        self._lbutton = Label(self, bg="light blue", fg="blue", font=("Courier New", 18), text="Button phase: waiting")
        self._lbutton.grid(row=6, column=0, columnspan=3, sticky=W)
        # Button question (purple)
        self._lbutton_question = Label(self, bg="light blue", fg="purple",
                                       font=("Courier New", 14),
                                       text="", wraplength=500, justify=LEFT)
        self._lbutton_question.grid(row=7, column=0, columnspan=3, sticky=W)
        # the toggle switches status
        self._ltoggles = Label(self,bg="light blue",fg="blue",font=("Courier New", 18),text="Toggles: waiting",wraplength=700,justify=LEFT)
        self._ltoggles.grid(row=4, column=0, columnspan=3, sticky=W)
        # Toggles question (purple)
        self._ltoggle_question = Label(self, bg="light blue", fg="purple",
                                       font=("Courier New", 14),
                                       text="", wraplength=500, justify=LEFT)
        self._ltoggle_question.grid(row=5, column=0, columnspan=3, sticky=W)
        # the strikes left
        self._lstrikes = Label(self,bg="light blue",fg="red",font=("Courier New", 18),text="Strikes left: ")
        self._lstrikes.grid(row=11, column=0, columnspan=3, sticky=W)
        self._lhints = Label(self, bg="light blue", fg="green", font=("Courier New",14), text= "Hints: ", wraplength=700, justify=LEFT)
        self._lhints.grid(row=12, column=0, columnspan=3, sticky=W)
        self._feedback = Label(self, bg="light blue", fg="blue", font=("Courier New", 14), text="", wraplength=700, justify=LEFT)
        self._feedback.grid(row=13, column=0, columnspan=3, sticky=W)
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
        # Clear widgets that are no longer needed
        self._lscroll.destroy()
        self._ltimer.destroy()
        self._lkeypad.destroy()
        self._lkeypad2.destroy()
        self._feedback.destroy()
        self._lfrozen_question.destroy()
        self._lbutton_question.destroy()
        self._ltoystory_question.destroy()
        self._lwires.destroy()
        self._lbutton.destroy()
        self._ltoggles.destroy()
        self._ltoggle_question.destroy()
        self._lstrikes.destroy()
        self._lhints.destroy()

        # Destroy Pause and Quit buttons if they were shown
        if SHOW_BUTTONS:
            self._bpause.destroy()
            self._bquit.destroy()

        # Show the result
        if success:
            message = "YOU WIN!\nTHE BOMB HAS BEEN DEFUSED!"
            color = "green"
        else:
            message = "YOU LOSE!\nTHE BOMB HAS EXPLODED!"
            color = "red"

        self._lresult = Label(
            self,
            bg="light blue",
            fg=color,
            font=("Courier New", 24, "bold"),
            text=message,
            justify=CENTER,
            wraplength=650
        )
        self._lresult.grid(
            row=0, column=0, columnspan=3,
            pady=20, sticky="nsew"
        )

        # Retry button
        self._bretry = tkinter.Button(
            self,
            bg="red",
            fg="white",
            font=("Courier New", 16),
            text="Retry",
            width=10,
            command=self.retry
        )
        self._bretry.grid(
            row=1, column=0, pady=10, padx=10
        )

        # Quit button
        self._bquit = tkinter.Button(
            self,
            bg="red",
            fg="white",
            font=("Courier New", 16),
            text="Quit",
            width=10,
            command=self.quit
        )
        self._bquit.grid(
            row=1, column=2, pady=10, padx=10
        )

    # Restart the game
    def retry(self):
        os.execv(sys.executable, [sys.executable] + sys.argv)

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


# The Frozen phase using phone-style multi-tap input
class FrozenKeypad(PhaseThread):
    def __init__(self, component, questions, name="Frozen Keypad"):
        super().__init__(name, component, questions)

        # Store the questions and keep track of the current one
        self._questions = questions
        self._question_number = 0
        self._score=0
        self._finished = False

        # Store the letters entered by the player
        self._value = ""

        # Store the key and letter currently being selected
        self._pending_key = None
        self._pending_letter = ""

        # Time of the most recent multi-tap press
        self._last_key_time = 0

        # Maximum time between presses to select another letter
        self._tap_delay = 0.8

        # Phone keypad letter combinations
        self._letters = {
            "2": "ABC",
            "3": "DEF",
            "4": "GHI",
            "5": "JKL",
            "6": "MNO",
            "7": "PRS",
            "8": "TUV",
            "9": "WXY"
        }

    # Returns the current question
    def get_prompt(self):
        if self._finished:
            if self._score >= 4: 
                return "DEFUSED"
            else:
                return f"FAILED ({self._score}/5)"
            
        return self._questions[self._question_number][0]

    # Returns the word currently being entered
    def get_input(self):
        return self._value + self._pending_letter

    # Moves the pending letter into the completed word
    def _finish_letter(self):
        if self._pending_letter:
            self._value += self._pending_letter
            self._pending_key = None
            self._pending_letter = ""

    # Processes a physical keypad press
    def _process_key(self, key):
        key = str(key)
        current_time = monotonic()

        # Submit the current answer
        if key == "#":
            self._finish_letter()
            self._submit_answer()
            return

        # Delete the last letter
        if key == "*":
            if self._pending_letter:
                self._pending_letter = ""
                self._pending_key = None
            elif self._value:
                self._value = self._value[:-1]
            return

        # Ignore keys that do not have letters
        if key not in self._letters:
            return

        # Pressing the same key quickly cycles through its letters
        if (key == self._pending_key and
                current_time - self._last_key_time <= self._tap_delay):

            letters = self._letters[key]
            current_index = letters.index(self._pending_letter)
            self._pending_letter = letters[(current_index + 1) % len(letters)]

        else:
            # Finish the previous letter before starting another
            self._finish_letter()

            # Start selecting a new letter
            self._pending_key = key
            self._pending_letter = self._letters[key][0]

        self._last_key_time = current_time

    # Checks the submitted word
    def _submit_answer(self):
        if self._defused:
            return

        answer = self._value.lower()
        correct_answer = self._questions[self._question_number][1].lower()

        if answer == correct_answer:
            self._score +=1
            self._failed = False
        else:
            self._failed = True
            
        # Move to the next question
        self._question_number += 1

        if self._question_number == len(self._questions):
            self._finished = True
            
            if self._score >= 4:
                self._defused = True

        # Clear the input for the next attempt
        self._value = ""
        self._pending_key = None
        self._pending_letter = ""

    # Runs the keypad monitoring thread
    def run(self):
        self._running = True

        while self._running and not self._finished:
            pressed_keys = self._component.pressed_keys

            if pressed_keys:
                # Process only the first key pressed
                key = pressed_keys[0]
                self._process_key(key)

                # Wait until the key is released
                while self._running and self._component.pressed_keys:
                    sleep(0.05)

            # Finalize a letter after the multi-tap timeout
            if (self._pending_letter and
                    monotonic() - self._last_key_time > self._tap_delay):
                self._finish_letter()

            sleep(0.05)

    # Returns the current keypad status
    def __str__(self):
        if self._finished:
            return self.get_prompt()
        
        return self.get_input()

# Uses four-digit codes from the manual for the Toy Story round.
class ToyStoryKeypad(PhaseThread):
    def __init__(self, component, questions, name="Toy Story Keypad"):
        super().__init__(name, component, questions)
        self._questions = questions
        self._question_number = 0
        self._score = 0
        self._finished = False
        self._value = ""
        self._submitted = False
        self._message = "Find the answer in the manual's code table."

    def get_prompt(self):
        if self._finished:
            if self._score >= 4:
                return "DEFUSED"
            else:
                return f"FAILED ({self._score}/5)"
        question = self._questions[self._question_number][0]
        return f"Question {self._question_number + 1}/{len(self._questions)}: {question}"

    def get_input(self):
        return self._value

    # Keeps the code as text so a starting zero is not lost.
    def _process_key(self, key):
        if not self._running or self._defused or self._submitted:
            return
        key = str(key)
        if key == "*":
            self._value = self._value[:-1]
        elif key == "#":
            if len(self._value) != 4:
                self._message = "Enter four digits before submitting."
                return
            self._failed = self._value != self._questions[self._question_number][1]
            self._submitted = True
        elif key in "0123456789" and len(key) == 1:
            if len(self._value) < 4:
                self._value += key
            else:
                self._message = "Four digits entered. Use * to correct or # to submit."

    # Called after the main program handles the answer and any strike.
    def next_question(self):
        if not self._submitted:
            return
        self._message = "Incorrect code. One strike." if self._failed else "Correct!"
        if not self._failed:
            self._score +=1
        self._question_number += 1
        self._value = ""
        self._failed = False
        if self._question_number == len(self._questions):
            self._finished = True
            if self._score >=4:
                self._defused= True
        self._submitted = False

    def run(self):
        self._running =True
        # Ignore a key held down before this round started.
        while self._running and self._component.pressed_keys:
            sleep(0.05)
        while self._running and not self._finished:
            keys = self._component.pressed_keys
            if keys:
                self._process_key(keys[0])
                # A held key should count as only one press.
                while self._running and self._component.pressed_keys:
                    sleep(0.05)
            sleep(0.05)

# the jumper wires phase
class Wires(PhaseThread):
    def __init__(self, component, target, name="Wires"):
        super().__init__(name, component, target)

        self._wire_names = ["Red", "Orange", "Yellow", "Green", "Brown"]
        self._previous_value = None

    def run(self):
        self._running = True

        # Read the actual initial states of all five wires.
        self._value = [bool(pin.value) for pin in self._component]
        self._previous_value = self._value[:]

        while self._running and not self._defused:

            # Read the current states.
            self._value = [bool(pin.value) for pin in self._component]

            # Check whether a wire was just pulled.
            for index in range(5):

                if (self._previous_value[index] and
                        not self._value[index]):

                    # Check whether this wire is supposed to be pulled.
                    required_wire = bool(
                        (self._target >> (4 - index)) & 1
                    )

                    # Wrong wire: give a strike.
                    if not required_wire:
                        self._failed = True
                        self._running = False
                        break

            # Check whether all required wires have been pulled.
            expected = [
                not bool((self._target >> (4 - index)) & 1)
                for index in range(5)
            ]

            if self._value == expected:
                self._defused = True

            # Update the previous wire positions.
            self._previous_value = self._value[:]

            sleep(0.05)

    # returns the jumper wires state as a string
    def __str__(self):
        if self._defused:
            return "DEFUSED"

        if self._failed:
            return "WRONG WIRE - STRIKE!"

        connected = [
            "Wire " + name
            for name, pin in zip(self._wire_names, self._component)
            if pin.value
        ]

        if len(connected) == 5:
            return "All wires connected"

        if not connected:
            return "No wires connected"

        # Put the first 3 wires on the first line
        wire_text = ", ".join(connected[:3])

        # Put the remaining wires on the second line
        if len(connected) > 3:
            wire_text += ",\n       " + ", ".join(connected[3:])

        return wire_text


# the pushbutton phase
class Button(PhaseThread):
    def __init__(self, component_state, component_rgb,  answers, questions, name="Button"):
        super().__init__(name, component_state, answers)
        self._rgb = component_rgb
        self._answers = answers
        self._questions= questions
        self._question_number = 0
        self._score = 0
        self._press_count = 0
        self._last_state = False
        self._deadline = 0
        self._finished = False

    # runs the thread
    def run(self):
        self._running = True
        self.set_blue()
        # set the RGB LED color
        self._rgb[0].value = True
        self._rgb[1].value = True
        self._rgb[2].value = False
        while self._running and not self._finished:
            current_state = self._component.value
            
            #detect a new press
            if current_state and not self._last_state:
                if self._press_count == 0:
                    self._press_count = 1
                    self._deadline = monotonic() + 0.5
                elif self._press_count == 1 and monotonic() <= self._deadline:
                    self._press_count = 2
                    
            #wait until the button is released
            if not current_state and self._last_state:
                #if there were 2 presses, checl the answer
                if self._press_count == 2:
                    self.check_answer()
            
            #if the player pressed once and did not press again, count it as 1 press after 0.5 seconds
            if self._press_count == 1 and monotonic() > self._deadline:
                self.check_answer()
            
            self._last_state = current_state
            
            sleep(0.02)
    
    def set_blue(self):
        self._rgb[0].value = True
        self._rgb[1].value = True
        self._rgb[2].value = False

    def set_green(self):
        self._rgb[0].value = True
        self._rgb[1].value = False
        self._rgb[2].value = True

    def set_red(self):
        self._rgb[0].value = False
        self._rgb[1].value = True
        self._rgb[2].value = True
            
    def check_answer(self):
        if self._finished:
            return
        
        # true = 1 press, false = 2 presses
        answer = self._press_count == 1
        #sets button to green if player presses true, red if player presses false, blue when button is active
        if answer:
            self.set_green()
        else:
            self.set_red()

        sleep(0.5)
        self.set_blue()
        #check answer
        if answer == self._answers[self._question_number]:
            self._score +=1
            
        self._question_number +=1
        self._press_count = 0
        
        if self._question_number >= len(self._answers):
            self._finished = True
            
            if self._score >= 4:
                self._defused = True
            else:
                self._failed = True

    # returns the pushbutton's state as a string
    def __str__(self):
        if self._finished:
            if self._score >=4 :
                return f"DEFUSED ({self._score}/5)"
            else:
                return f"FAILED ({self._score}/5)"
        return self._questions[self._question_number]


# the toggle switches phase
class Toggles(PhaseThread):
    def __init__(self, component, target, name="Toggles"):
        super().__init__(name, component, target)
        
        #keeps track of which question the player is answering
        self._question_number = 0
        self._score = 0
        self._finished = False
        self._wait_for_reset= False
        self._last_result= " "
        self._advance_pending = False
        
    # runs the thread
    def run(self):
        self._running = True

        while self._running and not self._finished:
            #read state of all foru switches
            self._value = [pin.value for pin in self._component]
            #check if all switches are off
            all_off = not any(self._value)
            
            #allow another attempt after all switches are off
            if all_off and self._wait_for_reset:
                self._wait_for_reset= False
                self._last_result= " "
                
                #move to next question after any answer
                self._question_number +=1
                self._advance_pending= False
                
                #all 5 questions answered
                if self._question_number == len(self._target):
                    self._finished = True
                    if self._score >= 4:
                        self._defused = True 
                
            #check a new selection
            elif not all_off and not self._wait_for_reset:
                    
                question, correct_answer = self._target[self._question_number]
                    
                correct_position= ord(correct_answer)- ord("A")
                    
                expected= [ i== correct_position for i in range(4)]
                    
                if self._value == expected :
                    self._score += 1
                    self._last_result = "Correct! Turn all switches OFF to move forward."
                    self._advance_pending= True
                        
                else:
                    self._last_result= "Incorrect! 5 seconds have been deducted from your time. Reset the toggles."
                    self._failed= True
                    
                self._wait_for_reset = True
                        
            sleep(0.1)
            

    # returns the toggle switches state as a string
        # returns the toggle switches state as a string
    def __str__(self):
        if self._finished:
            if self._score >= 4:
                return "DEFUSED"
            else:
                return f"FAILED ({self._score}/5)"
    
        question = self._target[self._question_number][0]

        if self._wait_for_reset:
            return (
                f'"{question}"\n'
                f"{self._last_result}"
            )

        return (
            f'"{question}"'
        )