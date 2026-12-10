#################################
# CSC 102 Defuse the Bomb Project
# Main program
# Team: DISNEY DEFUSERS
#################################
# import the configs
from bomb_configs import *
# import the phases
from bomb_phases import *

import pygame
# Initialize the sound system
pygame.mixer.init()
print("Audio system:", pygame.mixer.get_init())
# Load the sound effects
background_music = pygame.mixer.Sound("Background Music.mp3")
explosion_sound = pygame.mixer.Sound("Bomb Explosion Sound Effect.mp3")
incorrect_sound = pygame.mixer.Sound("Incorrect Sound Effect.mp3")
success_sound = pygame.mixer.Sound("Success Sound Effect.mp3")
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
    # Start background music and loop continuously
    background_music.play(-1)
    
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
    button = Button(component_button_state, component_button_RGB, BUTTON_ANSWERS, BUTTON_QUESTIONS)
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
    hints = ["HINT 1: Watermelon, strawberry, cherry", "HINT 4: Tree, wood, ground","HINT 2: Second color of the rainbow","HINT 3: they watch all the Original  shows."]
    
    if wire_number >= 1 and wire_number <= len(hints):
        hint = hints[wire_number - 1]

    if hint not in wire_hint_lines:
        wire_hint_lines.append(hint)

    gui._lhints["text"] = "Hints:\n"+"\n".join(wire_hint_lines)
        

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
        if frozen._finished:
            gui._lkeypad["text"] = f"Frozen: {frozen.get_prompt()}"
            gui._lfrozen_question["text"] = ""
        else:
            gui._lkeypad["text"] = "Frozen:"
            gui._lfrozen_question["text"] = (
                f"{frozen.get_prompt()}\n"
                f"Answer: {frozen.get_input()}"
            )
        # The Frozen phase is complete
        if frozen._failed:
            strike()
            frozen._failed = False
            frozen._show_error = True
            gui._feedback["text"] = "Incorrect answer. Try again."
            gui.after(1500, lambda: setattr(frozen, "_show_error", False))
            
        elif not getattr(frozen, "_show_error", False):
            gui._feedback["text"] = ""
            
    # Start each hardware phase after the previous round is complete.
    if frozen._finished and toggles.ident is None:
        frozen._running = False
        gui._lkeypad["text"] = f"Frozen: {frozen.get_prompt()}"
        gui._feedback["text"] = ""

        if not getattr(frozen, "_counted", False):
            active_phases -= 1
            frozen._counted = True

        if frozen._score >= 4 and not getattr(frozen, "_hint_shown", False):
            reveal_wire_hint(1)
            frozen._hint_shown = True

        toggles.start()
        
    if toggles._finished and button.ident is None:
        toggles._running = False
        gui._ltoggles["text"] = f"Toggles: {toggles}"
        gui._ltoggle_question["text"] = ""
        
        if not getattr(toggles, "_counted", False):
            active_phases -= 1
            toggles._counted = True
            
        if toggles._score >= 4 and not getattr(toggles, "_hint_shown", False):
            reveal_wire_hint(3)
            toggles._hint_shown = True
        button.start()

    # Handle each Toy Story submission before checking for completion.
    if toy_story._running:
        if toy_story._submitted:
            if toy_story._failed:
                strike()
            toy_story.next_question()
        if toy_story._finished:
            toy_story._running= False
            gui._lkeypad2["text"] = f"Toy Story: {toy_story.get_prompt()}"
            gui._ltoystory_question["text"] = ""
            gui._feedback["text"] = ""
            if not getattr(toy_story, "_counted", False):
                active_phases -= 1
                toy_story._counted = True

            if toy_story._score >=4 and not getattr(toy_story, "_hint_shown", False):
                reveal_wire_hint( 2)
                toy_story._hint_shown = True
            wires.start()
        else:
            gui._lkeypad2["text"] = "Toy Story:"
            gui._ltoystory_question["text"] = (
                f"{toy_story.get_prompt()}\n"
                f"Code: {toy_story.get_input()}"
            )
        
   
    if button._finished and toy_story.ident is None:
        button._running = False
        gui._lbutton["text"] = f"Button: {button}"
        gui._lbutton_question["text"] = ""
        if not getattr(button, "_counted", False):
            active_phases -= 1
            button._counted = True
            
        if button._score >= 4 and not getattr(button, "_hint_shown", False):
            reveal_wire_hint(4)
            button._hint_shown = True
        toy_story.start()
        

    # check the wires
    if wires._running or wires._failed:

        # update the GUI
        gui._lwires["text"] = f"Wires: {wires}"

        # the phase is defused
        if wires._defused:
            wires._running = False
            active_phases -= 1

        elif wires._failed:
            turn_off()
            gui.after(100, gui.conclusion, False)
            return

         
    # check the button
    if button._running:
        if button._finished:
            # update the GUI
            gui._lbutton["text"] = f"Button: {button}"
            gui._lbutton_question["text"]=""
        else:
            gui._lbutton["text"]="Button:"
            gui._lbutton_question["text"]=str(button)
        
        if button._failed:
            strike()
            button._failed = False

    # check the toggles
    if toggles._running:
        if toggles._finished:
            # update the GUI
            gui._ltoggles["text"] = f"Toggles: {toggles}"
            gui._ltoggle_question["text"] = ""
        else:
            gui._ltoggles["text"]= "Toggles:"
            gui._ltoggle_question["text"] = str(toggles)

        # the phase has failed -> strike
        if toggles._failed:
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
    if (active_phases == 0):
        turn_off(success = True)
        gui.after(100, gui.conclusion, True)
        return
    
    # check the phases again after a slight delay
    gui.after(100, check_phases)

# handles a strike
def strike():
    global strikes_left, timer
    
    # note the strike and play incorrect strike sound
    strikes_left -= 1
    incorrect_sound.play()
    #deduct 5 seconds from the timer
    timer._value= max(0, timer._value - 5)
    
    if strikes_left <= 0:
        turn_off()
        gui.after(100, gui.conclusion, False)

# turns off the bomb
def turn_off(success=False):
   # Stop background music
    background_music.stop()
    # Play the correct ending sound
    if success:
        success_sound.play()
    else:
        explosion_sound.play()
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

window.update_idletasks()
window.attributes("-fullscreen", True)

# initialize the bomb strikes and active phases (i.e., not yet defused)
strikes_left = NUM_STRIKES
active_phases = NUM_PHASES

# "boot" the bomb
gui.after(1000, bootup)

# display the LCD GUI
window.mainloop()

