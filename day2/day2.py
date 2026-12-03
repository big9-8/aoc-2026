import argparse
from typing import Optional
import pandas as pd

PATTERN = ['r', 'o', 'y', 'g', 'b', 'v']

def go_next(current_pos:str, instruct_pos:str):
    current_pos_ind = PATTERN.index(current_pos)
    instruct_pos_ind = PATTERN.index(instruct_pos)

    if instruct_pos_ind <= current_pos_ind:
        move_dist = instruct_pos_ind - current_pos_ind + len(PATTERN)
    else:
        move_dist = instruct_pos_ind - current_pos_ind

    return move_dist, instruct_pos

def read_instruct(instruct_file:str) -> int:
    with open(instruct_file) as f:
        instructions = f.readline()
    return instructions

def move_dist(instructions:str, current_pos:str) -> int:

    current_pos = 'r'
    dist = 0
    
    for char in instructions:
        move_dist, current_pos = go_next(
            current_pos = current_pos,
            instruct_pos = char,
        )
        dist += move_dist

    return dist

def reoder_instruct(instructions:str, start_char:str) -> str:

    start_char_ind = PATTERN.index(start_char)
    char_order = [start_char] + PATTERN[start_char_ind:0:-1] + PATTERN[-1:start_char_ind:-1]

    ins_counts = pd.Series(list(instructions)).value_counts() 

    new_instructions = ''
    for char in char_order:
        if char not in ins_counts.index: continue
        new_instructions += char * ins_counts[char]

    return new_instructions


def pt1(instruct_file:str) -> int:

    instructions = read_instruct(instruct_file)

    dist = move_dist(
        instructions = instructions, 
        current_pos = 'r',
    )

    return dist

def pt2(instruct_file:str) -> int:

    instructions = read_instruct(instruct_file)

    ordered_instructions = reoder_instruct(
        instructions = instructions,
        start_char = 'r',
    )

    dist = move_dist(
        instructions = ordered_instructions,
        current_pos = 'r',
    )

    return dist
    

def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'Instructions')

    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

if __name__ == "__main__":
    args = get_args()
    dist = pt1(args.Instructions)
    print(dist)
    dist2 = pt2(args.Instructions)
    print(dist2)
