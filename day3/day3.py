import argparse
from typing import Optional, NamedTuple
import itertools

from dataclasses import dataclass

trees = []

class Vector(NamedTuple):
    row:int
    col:int

# I know but its fine
@dataclass
class Square:
    tree1:Vector
    tree2:Vector
    found1:Vector
    found2:Vector
    vector:Vector

    def __eq__(self, other):
        return type(self) == type(other) and self.set == other.set

    @property
    def set(self):
        return {
            self.tree1,
            self.tree2,
            self.found1,
            self.found2,
        }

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

    def _2_row_grid_squares(self, idx1, idx2):
        common_cols = self.sets[idx1] & self.sets[idx2]
        row_dist = abs(idx2 - idx1)

        # col is left side of square if another col is row_dist to the right
        squares = 0
        for col in common_cols:
            right_col = col + row_dist
            if right_col in common_cols:
                squares += 1
        return squares

    def _check_vector_bounds(self, vector:Vector):
        # test point must be positive and in map
        return all([
            vector.row >= 0,
            vector.col >= 0,
            vector.row < self.height,
            vector.col < self.width,
        ])

    def _check_2_rotated(self, test_vector:Vector, tree1:Vector, tree2:Vector):
        '''Check if two trees make part of a square given a test vector (can be rotated)'''
        test_2 = Vector(
            row = tree2.row + test_vector.row,
            col = tree2.col + test_vector.col
        )

        test_1 = Vector(
            row = tree1.row + test_vector.row,
            col = tree1.col + test_vector.col
        )

        # if vectors are both valid
        if self._check_vector_bounds(test_2) and self._check_vector_bounds(test_1):
            # if both tests have trees
            if test_2.col in self.sets[test_2.row] and test_1.col in self.sets[test_1.row]:
                trees.append(Square(
                    tree1, 
                    tree2, 
                    test_1, 
                    test_2,
                    test_vector
                ))
                return True
        return False

    def _4_row_squares(self, idx1, idx2):

        squares = 0

        # sign matters now, using 2 as starting point (its above 1)
        row_dist = idx1 - idx2 
        
        # for any 2 squares
        for col_idx2, col_idx1 in itertools.product(self.sets[idx2], self.sets[idx1]):
            col_dist = col_idx1 - col_idx2

            # known trees
            tree2 = Vector(
                row = idx2,
                col = col_idx2
            )
            tree1 = Vector(
                row = idx1,
                col = col_idx1
            )

            # flip col sign
            vec_a = Vector(
                row = -1 * col_dist,
                col = row_dist
            )

            # flip row sign
            vec_b = Vector(
                row = col_dist,
                col = -1 * row_dist
            )

            if vec_a.col > 0 and vec_a.row > 0:
                if self._check_2_rotated(vec_a, tree1, tree2):
                    squares += 1
            elif vec_b.col > 0 and vec_b.row > 0:
                if self._check_2_rotated(vec_b, tree1, tree2):
                    squares += 1
            elif vec_a.row == 0:
                if self._check_2_rotated(vec_a, tree1, tree2):
                    squares += 1
            elif vec_b.row == 0:
                if self._check_2_rotated(vec_b, tree1, tree2):
                    squares += 1

        return squares

    def get_grid_squares(self):
        square_count = 0
        # for each row index
        for idx1 in range(0, len(self.sets)):
            # loop through all rows ABOVE it (so I dont have to think abt ex/inclusive)
            if idx1 != 0:
                for idx2 in range(0, idx1):
                    found_squares = self._2_row_grid_squares(idx1, idx2)
                    square_count += found_squares
        return square_count

    def get_all_squares(self):
            square_count = 0
            # for each row index
            for idx1 in range(0, len(self.sets)):
                # loop through all rows ABOVE it (so I dont have to think abt ex/inclusive)
                if idx1 != 0:
                    for idx2 in range(0, idx1):
                        found_squares = self._4_row_squares(idx1, idx2)
                        square_count += found_squares
            return square_count


def read_map(map_file:str) -> Map:
    # read map in
    with open(map_file) as f:
        map_lines = f.readlines()

    return Map(map_lines)
    
def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'map')
    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

if __name__ == "__main__":
    args = get_args()
    map = read_map(args.map)
    ans1 = map.get_grid_squares()
    print(ans1)
    ans2 = map.get_all_squares()

    # debug garbage
    for idx, tree_square in enumerate(trees):
        test = trees[0:idx-1]+['AHHH']+trees[idx+1:-1]
        if tree_square in test:
            print(idx, test.index(tree_square))

    print(ans2)
    pass
