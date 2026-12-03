#################################
# CSC 102 Defuse the Bomb Project
# Main program
# Team: DISNEY DEFUSERS
#################################

# import the configs
from bomb_configs import *
# import the phases
from bomb_phases import *

#nghi is adding something here
###########
# functions
###########
# generates the bootup sequence on the LCD
def bootup(n=0):
    # if we're not animating (or we're at the end of the bootup text)
    if (not ANIMATE or n == len(boot_text)):
        # if we're not animating, render the entire text at once (and don't process \x00)
        if (not ANIMATE):
            gui._lscroll["text"] = boot_text.replace("\x00", "")
        # configure the remaining GUI widgets
        gui.setup()

        # connect the Start button to start_game()
        gui._startButton.configure(command=start_game)
    else:
        # add the next character (but don't render \x00 since it specifies a longer pause)
        if (boot_text[n] != "\x00"):
            gui._lscroll["text"] += boot_text[n]

        # scroll the next character after a slight delay (\x00 is a longer delay)
        gui.after(25 if boot_text[n] != "\x00" else 750, bootup, n + 1)

# Sets up Carter's two keyboard rounds.
# Sets up the Frozen physical keypad
def setup_keyboard():
    global frozen, toy_story
    
    if RPi: 
        # Create the Frozen keypad phase
        frozen = FrozenKeypad(component_keypad, FROZEN_QUESTIONS)
        frozen.start()
        toy_story = ToyStoryKeypad(component_keypad, TOY_STORY_QUESTIONS)
        
        # Display the first Frozen question
        gui._lkeypad["text"] = f"Frozen: {frozen.get_prompt()}"

        # Keep Toy Story inactive for now
        gui._lkeypad2["text"] = "Toy Story: waiting"

        # Display keypad instructions
        #gui._feedback["text"] = "Use the keypad to enter your answer. # submits; * deletes."

def start_game():
#CREATE THE GAME GUI
    gui.start()
    #setup the hardware phases
    if RPi:
        setup_phases()
        
    #setup the keyboard questions
    setup_keyboard()
    
    #begin checking phases
    if RPi: 
        check_phases()

# sets up the phase threads
def setup_phases():
    global timer, wires, button, toggles, wire_hint_lines
    #set up the hint for wires after each phase
    wire_hint_lines = []
    # setup the timer thread
    timer = Timer(component_7seg, COUNTDOWN)
    # bind the 7-segment display to the LCD GUI so that it can be paused/unpaused from the GUI
    gui.setTimer(timer)
    # setup the jumper wires thread
    wires = Wires(component_wires, wires_target)
    # setup the pushbutton thread
    button = Button(component_button_state, component_button_RGB, BUTTON_ANSWERS)
    button.set_blue()
    # bind the pushbutton to the LCD GUI so that its LED can be turned off when we quit
    gui.setButton(button)
    # setup the toggle switches thread
    toggles = Toggles(component_toggles, TOGGLE_QUESTIONS)

    # start the phase threads
    timer._running = True
    timer.start()
    
    def reveal_wire_hint(wire_number):
        """Show one new safe-wire hint when a previous phase is competed"""
        hint1 = "Watermelon, strawberry, cherry"
        wire_hint_lines.append(hint1)
        hint2 = "Tree, wood, ground"
        wire_hint_lines.append(hint2)
        hint3 = "Second color of the rainbow"
        wire_hint_lines.append(hint3)
        hint4 = "theY watchE aLL the Original  shoWs."
        wire_hint_lines.append(hint4)
        
        gui_lwires["text"] = "\n".join(wire_hint_lines)
        

# checks the phase threads
def check_phases():
    global active_phases
    
    # check the timer
    if (timer._running):
        # update the GUI
        gui._ltimer["text"] = f"Time left: {timer}"
    else:
        # the countdown has expired -> explode!
        # turn off the bomb and render the conclusion GUI
        turn_off()
        gui.after(100, gui.conclusion, False)
        # don't check any more phases
        return
        # Check the Frozen keypad
    if frozen._running:
        # Update the LCD with the current question and entered answer
        gui._lkeypad["text"] = f"Frozen: {frozen.get_prompt()}"

        # Display the letters currently entered
        gui._feedback["text"] = f"Answer: {frozen.get_input()}"

        # The Frozen phase is complete
        if frozen._defused:
            frozen._running = False
            active_phases -= 1
            gui._feedback["text"] = "Frozen complete!"

        # An incorrect answer results in a strike
        elif frozen._failed:
            strike()
            frozen._failed = False
            gui._feedback["text"] = "Incorrect answer. Try again."
            
    # Start each hardware phase after the previous round is complete.
    if frozen._defused and toggles.ident is None:
        frozen._running = False

        if not getattr(frozen, "_counted", False):
            active_phases -= 1
            frozen._counted = True

        if not getattr(frozen, "_hint_shown", False):
            reveal_wire_hint(1)
            frozen._hint_shown = True

        toggles.start()
        
    if toy_story._defused and wires.ident is None:
        gui._answer["state"] = DISABLED
        
        if not getattr(frozen, "_counted", False):
            active_phases -= 1
            toy_story._counted = True

        if not getattr(toy_story, "_hint_shown", False):
            active_phases -= 1
            reveal_wire_hint( 2)
            toy_story._counted = True
        wires.start()
        
    if toggles._defused and button.ident is None:
        toggles._running = False
        active_phase -=1
        
        if not getattr(frozen, "_counted", False):
            active_phases -= 1
            toggles._counted = True
            
        if not getattr(toggles, "_hint_shown", False):
            reveal_wire_hint(3)
            toggles._hint_shown = True
        button.start()

    # Handle each Toy Story submission before checking for completion.
    if toy_story._running:
        if toy_story._submitted:
            if toy_story._failed:
                strike()
            toy_story.next_question()
        gui._lkeypad2["text"] = f"Toy Story: {toy_story.get_prompt()}"
        gui._feedback["text"] = (f"{toy_story._message} Code: {toy_story.get_input()}\n"
                                 "# submits; * deletes.")
        if toy_story._defused:
            toy_story._running = False
            active_phases -= 1
            gui._feedback["text"] = f"{toy_story._message} Toy Story complete!"

    
    if button._defused and toy_story.ident is None:
        button._running = False
        active_phase -=1
        
        if not getattr(frozen, "_counted", False):
            active_phases -= 1
            button._counted = True
            
        if not getattr(button, "_hint_shown", False):
            reveal_wire_hint(4)
            button._hint_shown = True
        toy_story.start()
        
    # check the wires
    if (wires._running):
        # update the GUI
        gui._lwires["text"] = f"Wires: {wires}"
        # the phase is defused -> stop the thread
        if (wires._defused):
            wires._running = False
            active_phases -= 1
        # the phase has failed -> strike
        elif (wires._failed):
            strike()
            # reset the wires
            wires._failed = False
            
    # Check the wires phase.
    if phase_started["wires"]:
        gui._lwires["text"] = f"Wires: {wires}"

        # Wrong wire means immediate explosion.
        if wires._failed:
            gui._lwires["text"] = "WRONG WIRE! THE BOMB EXPLODED."
            turn_off()
            gui.after(100, gui.conclusion, False)
            return

        # All correct wires have been pulled.
        if wires._defused:
            wires._running = False
            phase_started["wires"] = False
            active_phases -= 1
            gui._lwires["text"] = "Wires: DEFUSED!"
            
    # check the button
    if (button._running):
        # update the GUI
        gui._lbutton["text"] = f"Button: {button}"
        # the phase is defused -> stop the thread
        if (button._defused):
            button._running = False
            active_phases -= 1
        # the phase has failed -> strike
        elif (button._failed):
            strike()
            # reset the button
            button._failed = False
    # check the toggles
    if (toggles._running):
        # update the GUI
        gui._ltoggles["text"] = f"Toggles: {toggles}"
        # the phase is defused -> stop the thread
        if (toggles._defused):
            toggles._running = False
            active_phases -= 1
        # the phase has failed -> strike
        elif (toggles._failed):
            strike()
            # reset the toggles
            toggles._failed = False

    # note the strikes on the GUI
    gui._lstrikes["text"] = f"Strikes left: {strikes_left}"
    # too many strikes -> explode!
    if (strikes_left <= 0):
        # turn off the bomb and render the conclusion GUI
        turn_off()
        gui.after(1000, gui.conclusion, False)
        # stop checking phases
        return

    # Share the physical keypad only after the earlier phases finish.
    if button._defused and not frozen.is_alive() and toy_story.ident is None:
        toy_story._running = True
        toy_story.start()
    if toy_story._defused and wires.ident is None:
        wires.start()

    # the bomb has been successfully defused!
    if (active_phases == 0):
        # turn off the bomb and render the conclusion GUI
        turn_off()
        gui.after(100, gui.conclusion, True)
        # stop checking phases
        return

    # check the phases again after a slight delay
    gui.after(100, check_phases)

# handles a strike
def strike():
    global strikes_left
    
    # note the strike
    strikes_left -= 1

# turns off the bomb
def turn_off():
    # stop all threads
    timer._running = False
    frozen._running = False
    toy_story._running = False
    wires._running = False
    button._running = False
    toggles._running = False

    # turn off the 7-segment display
    component_7seg.blink_rate = 0
    component_7seg.fill(0)
    # turn off the pushbutton's LED
    for pin in button._rgb:
        pin.value = True

######
# MAIN
######

# initialize the LCD GUI
window = Tk()
gui = Lcd(window)

# initialize the bomb strikes and active phases (i.e., not yet defused)
strikes_left = NUM_STRIKES
active_phases = NUM_PHASES

# "boot" the bomb
gui.after(1000, bootup)

# display the LCD GUI
window.mainloop()

