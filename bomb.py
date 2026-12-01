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
def setup_keyboard():
    global frozen, toy_story
    frozen = KeyboardRound(FROZEN_QUESTIONS)
    toy_story = KeyboardRound(TOY_STORY_QUESTIONS)
    gui._lkeypad["text"] = f"Frozen: {frozen.get_prompt()}"
    gui._lkeypad2["text"] = "Toy Story: waiting"
    gui._answer["state"] = NORMAL
    gui._answer.bind("<Return>", submit_answer)
    gui._answer.focus_set()
    gui._feedback["text"] = "Type the missing word, then press Enter."
    if not RPi:
        gui._ltimer["text"] = "Keyboard practice only (no hardware or countdown)"

# Checks an answer when Enter is pressed.
def submit_answer(event=None):
    global active_phases
    if gui._answer["state"] == DISABLED:
        return "break"
    if RPi and (not timer._running or timer._value <= 0 or timer._paused or strikes_left <= 0):
        return "break"
    if not frozen._defused:
        current_round = frozen
    else:
        if RPi and not button._defused:
            return "break"
        current_round = toy_story
    result = current_round.submit(gui._answer.get())
    gui._answer.delete(0, END)
    if result is None:
        gui._feedback["text"] = "Type an answer before pressing Enter."
        return "break"
    if not result:
        gui._feedback["text"] = "Not quite. Try this question again."
        if RPi:
            strike()
            gui._lstrikes["text"] = f"Strikes left: {strikes_left}"
    else:
        gui._feedback["text"] = "Correct!"
        if current_round._defused:
            active_phases -= 1
            gui._answer["state"] = DISABLED
            if current_round is frozen:
                gui._feedback["text"] = "Frozen complete. Next are the toggles and button."
                if not RPi:
                    gui._answer["state"] = NORMAL
                    gui._feedback["text"] = "Practice: now type the Toy Story character's full name."
            else:
                gui._feedback["text"] = "Toy Story complete. The keyboard rounds are finished."
    gui._lkeypad["text"] = f"Frozen: {frozen.get_prompt()}"
    if frozen._defused:
        gui._lkeypad2["text"] = f"Toy Story: {toy_story.get_prompt()}"
    return "break"

def start_game():
#CREARE THE GAME GUI
    gui.start()
    #setup the keyboard questions
    setup_keyboard()
    #setup the hardware phases
    if RPi:
        setup_phases()
        check_phases()

# sets up the phase threads
def setup_phases():
    global timer, wires, button, toggles
    # setup the timer thread
    timer = Timer(component_7seg, COUNTDOWN)
    # bind the 7-segment display to the LCD GUI so that it can be paused/unpaused from the GUI
    gui.setTimer(timer)
    # setup the jumper wires thread
    wires = Wires(component_wires, wires_target)
    # setup the pushbutton thread
    button = Button(component_button_state, component_button_RGB, button_target, button_color, timer)
    # bind the pushbutton to the LCD GUI so that its LED can be turned off when we quit
    gui.setButton(button)
    # setup the toggle switches thread
    toggles = Toggles(component_toggles, TOGGLE_QUESTIONS)

    # start the phase threads
    timer._running = True
    timer.start()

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
    # Start each hardware phase after the previous round is complete.
    if frozen._defused and toggles.ident is None:
        toggles.start()
    if toggles._defused and button.ident is None:
        button.start()
    if button._defused and not toy_story._defused and gui._answer["state"] == DISABLED:
        gui._answer["state"] = NORMAL
        gui._answer.focus_set()
        gui._feedback["text"] = "Type the character's full name, then press Enter."
    if toy_story._defused and wires.ident is None:
        wires.start()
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
    gui._answer["state"] = DISABLED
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

