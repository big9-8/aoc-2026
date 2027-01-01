import logging
import argparse
import sys
from typing import Optional, NamedTuple, Optional, Self, Protocol
from dataclasses import dataclass
from functools import cache

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
logger.addHandler(handler)

class Coord(NamedTuple):
    x:int
    y:int

class Node(Protocol):
    @property
    def node_name(self) -> str:
        ...

    def resolve(self, tracker:dict[str, Self]) -> Coord:
        ...

class ResolvedNode():
    def __init__(self, node_name:str, coords:Coord):
        self.node_name = node_name
        self.coords = coords

    def resolve(self, tracker:dict[str, Node]):
        return self.coords

class UnresolvedBetween():
    def __init__(self, line:str):
        '''ex. D is between E and B'''
        self.node_name, remaining = line.split(' is between ')
        self.ref_name1, self.ref_name2 = remaining.split(' and ')

    def resolve(self, tracker:dict[str, Node]):
        ref_coords1 = tracker[self.ref_name1].resolve(tracker)
        ref_coords2 = tracker[self.ref_name2].resolve(tracker)
        return Coord(
            (ref_coords1.x + ref_coords2.x)/2,
            (ref_coords1.y + ref_coords2.y)/2
        )

class UnresolvedFrom():
    def __init__(self, line:str):
        '''ex. B is +17,-161 from A'''
        self.node_name, remaining = line.split(' is ')
        coord_str, self.ref_name1 = remaining.split(' from ')
        self.from_directions = Coord(*[int(e) for e in coord_str.split(',')])

    def resolve(self, tracker:dict[str, Node]):
        ref_coords = tracker[self.ref_name1].resolve(tracker)
        return Coord(
            ref_coords.x + self.from_directions.x,
            ref_coords.y + self.from_directions.y
        )
    
def resolved_from_line(line:str):
    '''ex. A is at 10606,13707'''
    name, coord_str = line.split(' is at ')
    coord = Coord(*[int(e) for e in coord_str.split(',')])
    return ResolvedNode(name, coord)

def pt1(node_dict:dict[str, Node]):
    return node_dict['SHOVEL'].resolve(node_dict)

def read_file(input_file:str) -> dict[str, Node]:
    '''read input in'''
    logger.info('Creating unresolved nodes from file...')

    with open(input_file) as f:
        input_lines = f.read().splitlines()

    tracker = {}
    for line in input_lines:
        if ' at ' in line:
            node = resolved_from_line(line)
            tracker[node.node_name] = node
        elif ' between ' in line:
            node = UnresolvedBetween(line)
            tracker[node.node_name] = node
        elif ' from ' in line:
            node = UnresolvedFrom(line)
            tracker[node.node_name] = node
        else:
            raise ValueError('Unknown instruction type ' + line)

    return tracker

def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'input_file')
    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

def main():
    args = get_args()
    node_dict = read_file(args.input_file)
    
    ans1 = pt1(node_dict)
    # ans2 = pt2()
    print(ans1)
    # print(ans2)

if __name__ == "__main__":
    main()