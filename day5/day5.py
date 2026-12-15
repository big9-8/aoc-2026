import argparse
from typing import Optional
import re
import numpy as np
from dataclasses import dataclass

# I think we do one big function that, checks each button in the input string, finds the button type and value(s) (if applicable) then adds
# all the created functions to a list. Then just call every function, get uniques, call every func on those numbers, and so on
@dataclass
class CallableWithHelp:
    func:callable
    help_text:str

    def __call__(self, *args, **kwargs):
        return self.func(*args, **kwargs)

    def __repr__(self):
        return self.help_text
    
def get_append_func(button_value:int):
    def _append_func(current_value:int):
        if current_value == 0:
            return button_value
        else: 
            return int(
                str(current_value) + str(button_value)
            )
    help_text = f'''[{button_value}]: When pressed, appends {button_value} to the displayed value. (If the displayed value was 0, it is replaced with {button_value} instead.)'''
    return CallableWithHelp(_append_func, help_text)

def get_multiply_func(button_value:int):
    def _multiply_func(current_value:int):
        return current_value * button_value
    help_text = f'''[*{button_value}]: When pressed, multiplies the displayed value by {button_value}.'''
    return CallableWithHelp(_multiply_func, help_text)

def get_divide_func(button_value:int):
    def _divide_func(current_value:int):        
        return current_value // button_value
    help_text = f'''[/{button_value}]: When pressed, divides the displayed value by {button_value}, rounded down.'''
    return CallableWithHelp(_divide_func, help_text)

def get_replace_func(button_target_value:int, button_replacement_value:int):
    def _replace_func(current_value:int):
        return int(re.sub(
            str(button_target_value), 
            str(button_replacement_value), 
            str(current_value)
        ))
    help_text = f'''[{button_target_value}->{button_replacement_value}]: When pressed, replaces all instances of {button_target_value} in the displayed value with {button_replacement_value}.'''
    return CallableWithHelp(_replace_func, help_text)

def get_base_x_func(button_str:str, base:int):
    def _base_x_func(current_value:int):
        # try each power of x, divide, if it's >= 10 try the next power
        result = 0
        power = 0
        while current_value / (base**power) >= base:
            power += 1

        # when its below 10, integer divide, the result is a digit, num % power is the new number, repeat
        while power >= 0:
            result += (current_value // (base**power)) * (10**power)
            current_value = current_value % (base**power)
            power -= 1

        # man I wish I was cool and could do cool bit stuff
        return result
    help_text = f'''[{button_str}]: When pressed, replaces the displayed value with the digits of its base-{base} representation.'''
    return CallableWithHelp(_base_x_func, help_text)

def get_backspace_func():
    def _backspace_func(current_value:int):
        if len(str(current_value)) == 1:
            return 0
        else:
            return int(str(current_value)[:-1])
    help_text = '''[bksp]: When pressed, removes the rightmost digit of the displayed value. (If the displayed value only had one digit, the value becomes 0 instead.) '''
    return CallableWithHelp(_backspace_func, help_text)

def get_funcs(buttons:list[str]) -> list[callable]:

    funcs = []

    for butt in buttons: #lol

        if butt == 'bksp':
            funcs.append(get_backspace_func())
        elif butt == 'oct':
            funcs.append(get_base_x_func('oct', 8))
        elif '->' in butt: #lmao
            a, b = [int(num) for num in butt.split('->')]
            funcs.append(get_replace_func(a, b))
        elif '/' in butt:
            num = int(butt.strip('/'))
            funcs.append(get_divide_func(num))
        elif '*' in butt:
            num = int(butt.strip('*'))
            funcs.append(get_multiply_func(num))
        else:
            num = int(butt)
            funcs.append(get_append_func(num))

    return funcs

def x_steps_values(funcs:list[callable], steps:int, start_val:int = 0) -> list[int]:

    vals = {tuple([-1]):start_val}
    for _ in range(0,steps):
        new_vals = {}
        for func_idx, func in enumerate(funcs):
            for key, val in vals.items():
                new_vals[key+tuple([func_idx])] = func(val)

        vals.update(new_vals)

    return list(set(vals.values()))

def x_digits_values(funcs:list[callable], digits:int, start_val:int = 0) -> list[int]:

    lim = 10**digits

    vals = [start_val]
    i = 0
    while i < len(vals):
        for func in funcs:
            new_val = func(vals[i])
            if new_val < lim and new_val not in vals:
                vals.append(new_val)
        i += 1

    return vals
    
def pt1(buttons:list[str], steps:int):
    funcs = get_funcs(buttons)
    vals = x_steps_values(funcs, steps)
    return np.sum(vals)

def pt2(buttons:list[str], digits:int):
    funcs = get_funcs(buttons)
    vals = x_digits_values(funcs, digits)
    return np.sum(vals)

def read_file(input_file:str) -> list[list]:
    '''read input in'''
    with open(input_file) as f:
        input_text = f.read().strip()

    # split and remove brackets
    buttons = [t[1:-1] for t in input_text.split()]

    return buttons

def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'buttons')
    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

if __name__ == "__main__":
    args = get_args()
    buttons = read_file(args.buttons)
    ans1 = pt1(buttons, 3)
    print(ans1)
    ans2 = pt2(buttons, 4)
    print(ans2)