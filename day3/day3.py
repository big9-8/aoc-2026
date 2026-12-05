import argparse
from typing import Optional

class Map:
    def __init__(self, text_lines:list[str]):
        # 1 set per row containing col nums that have trees
        self.sets = [
            set([
                # enumerate all characters, save index
                ind for ind, char in enumerate(row_text) 
                # BUT only if character is tree
                if char=='#'
            ])
            for row_text in text_lines
        ]
        self.width = len(text_lines[0])
        self.height = len(text_lines)

    def _2_row_squares(self, idx1, idx2):
        common_cols = self.sets[idx1] & self.sets[idx2]
        row_dist = abs(idx2 - idx1)

        # col is left side of square if another col is row_dist to the right
        squares = 0
        for col in common_cols:
            right_col = col + row_dist
            if right_col in common_cols:
                squares += 1
        return squares

    def get_squares(self):
        square_count = 0
        # for each row index
        for idx1 in range(0, len(self.sets)):
            # loop through all rows ABOVE it (so I dont have to think abt ex/inclusive)
            if idx1 != 0:
                for idx2 in range(0, idx1):
                    # debug garbage
                    found_squares = self._2_row_squares(idx1, idx2)
                    square_count += found_squares
        return int(square_count)


def read_map(map_file:str) -> Map:
    # read map in
    with open(map_file) as f:
        map_lines = f.readlines()

    return Map(map_lines)

def pt1(map_file:str) -> int:
    map = read_map(map_file)
    return map.get_squares()
    
    
def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'map')
    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

if __name__ == "__main__":
    args = get_args()
    ans1 = pt1(args.map)
    print(ans1)