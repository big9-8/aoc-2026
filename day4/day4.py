import argparse
from typing import Optional
import numpy as np
import math

def check_array_for_solution(array:np.array) -> bool:
    ''' if there are more than 1 non-? character in ANY column, solution is invalid '''
    for col in range(0, array.shape[1]):
        col_chars = set(array[:, col])
        col_chars.discard('?')
        if len(col_chars) > 1:
            return False
    return True

def pt1(barcodes:list[str]) -> int:
    count = 0
    for barcode in barcodes:

        # start from number of unique characters
        unique_chars = set(barcode)
        unique_chars.discard('?')
        start_length = len(unique_chars)

        # if it's only ? any one char will work
        if start_length == 0:
            count += 1
            continue
        
        # look for solutions of lengths from num of unique charaters to barcode length
        for test_length in range(start_length, len(barcode)+1):
            # add characters to make even array
            if (len(barcode)%test_length) != 0:
                even_barcode = list(barcode + '?'*(test_length - (len(barcode)%test_length)))
            else: 
                even_barcode = list(barcode)

            # make array where num of columns is test solution length, add rows to fit whole barcode
            array = np.vstack([
                even_barcode[ n * test_length : (n+1) * test_length ] 
                for n in range(0, (len(even_barcode) // test_length))
            ])

            # if there are more than 1 non-? character in ANY column, solution is invalid
            solution_passed = check_array_for_solution(array)

            if solution_passed:
                count += test_length
                break

        if not solution_passed:
            print(array)
            raise ValueError("NO SOLUTION FOUND: "+barcode)

    return count

def pt2(barcodes:list[str]) -> int:
    '''sometimes it literally just works'''
    barcode = [''.join(barcodes)]
    return pt1(barcode)

def read_barcodes(input_file:str) -> list[list]:
    '''read input in'''
    with open(input_file) as f:
        input_lines = f.read().splitlines()

    return input_lines
    
def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'barcodes')
    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

if __name__ == "__main__":
    args = get_args()
    barcodes = read_barcodes(args.barcodes)
    ans1 = pt1(barcodes)
    print(ans1)
    ans2 = pt2(barcodes)
    print(ans2)