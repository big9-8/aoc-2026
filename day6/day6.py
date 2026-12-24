import argparse
from typing import Optional, Self, NamedTuple
import logging 
import sys
import numpy as np
import pandas as pd
import json
from functools import cached_property
import math

sys.setrecursionlimit(10000) 

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
handler = logging.StreamHandler(sys.stdout)
logger.addHandler(handler)

class Coord(NamedTuple):
    x:int
    y:int

    @cached_property
    def mag(self):
        return (self.x**2 + self.y**2)**0.5

class Node:
    def __init__(self, num:int):
        self.num = num
        self.connections:list[Self] = []
        self.edge_dist = -1
        self.coords:Coord

    def __repr__(self):
        conn_nums = ", ".join([str(n.num) for n in self.connections])
        return f"Node {self.num}. Currently connected to nodes: {conn_nums}"

    def add_connection(self, node):
        if node not in self.connections:
            self.connections.append(node)

    @property
    def is_edge(self):
        return len(self.connections) < 4

    @property
    def is_corner(self):
        return len(self.connections) == 2

    def _bread_search(self, ref_node_nums:list[int]):
        '''find the breadge'''

        dist = 0
        self.found_dist_dict = {} # node num : dist

        # if this is a reference node... yeah I missed this one ngl
        if self.num in ref_node_nums:
            self.found_dist_dict[self.num] = dist

        last_checked = [self]
        exclude = [self]

        while any([num not in self.found_dist_dict.keys() for num in ref_node_nums]):
            # check next onion layer of nodes
            dist += 1
            check:list[Node] = []
            # add a node's connection to the list to be checked if it hasn't been checked already and isn't aready on the list to check
            for node in last_checked:
                for conn in node.connections:
                    if conn not in exclude and conn not in check:
                        check.append(conn)

            # if we found a reference node save it's dist
            for check_node in check:
                if check_node.num in ref_node_nums:
                    self.found_dist_dict[check_node.num] = dist

            last_checked = check
            exclude.extend(last_checked)


    def propagate_edge(self, previous_edge_dist:int):

        # if this node is further from the edge than this connection makes it (or uninitialized), it needs to be propagated
        if self.edge_dist == -1 or self.edge_dist > previous_edge_dist + 1:

            # update dist. make sure its not an uninitialized edge first
            if self.is_edge:
                self.edge_dist = 0
            else:
                self.edge_dist = previous_edge_dist + 1

            # once we have this nodes new dist, propagate it out
            for node in self.connections:
                node.propagate_edge(self.edge_dist)

class NodeMap:
    def __init__(self):
        self.nodes:dict[int, Node] = {}

    @property
    def node_nums(self) -> list[int]:
        if self.nodes:
            return list(self.nodes.keys())
        else:
            return []
        
    def add_node(self, node_num:int, connect_nums:list[int]):

        # check if we already made this node as a connection
        if node_num not in self.node_nums:
            # initialize node
            node = Node(node_num)

            # add the original FIRST SO WE DONT INFINTELY RECURSE LIKE A MORON
            self.nodes[node_num] = node

        # if we have made it just retireve that
        else:
            node = self.nodes[node_num]

        # if it came with connections, add those as Nodes
        if connect_nums:
            for conn_num in connect_nums:

                # if it's not in NodeMap yet, there isnt a node with this number yet
                if conn_num not in self.node_nums:

                    # add it with a connection back to the Node we're making
                    self.add_node(conn_num, [node_num])

                # if it is, we just need to add the connections
                else:
                    found_node = self.nodes[conn_num]
                    node.add_connection(found_node)
                    found_node.add_connection(node)

        pass

    def _explore_map(self):
        for node in self.nodes.values():
            if node.is_edge:
                node.propagate_edge(0)
                break

    def calc_array(self, ref_dict:dict[int,Coord]):

        def _get_data_col_name(num:int):
            return 'node'+str(num)+'_dist'

        cols = ['node_num'] + [_get_data_col_name(n) for n in ref_dict.keys()]
        dist_df_setup = []

        # for each node, get dist from each reference point. Add to df for search
        for node in self.nodes.values():
            node._bread_search(ref_dict.keys())
            this_df_setup = {'node_num':node.num}
            for ref_node_num in ref_dict.keys():
                this_df_setup[_get_data_col_name(ref_node_num)] = node.found_dist_dict[ref_node_num]
            dist_df_setup.append(this_df_setup)

        dist_df = pd.DataFrame(dist_df_setup)

        # fine we're doing math ig
        # first use first 2 ref points
        def get_candidate_positions(ref_coord_0:Coord, ref_coord_1:Coord, d0, d1):
            ref_vector_0_1 = Coord(
                x = ref_coord_1.x - ref_coord_0.x,
                y = ref_coord_1.y - ref_coord_0.y
            )
            
            ref_angle_0_1 = math.atan2(**ref_vector_0_1)
            
            rel_target_angle_0_1 = math.acos(
                (d0**2 + d1**2 - ref_vector_0_1.mag**2)/(2*d0*d1)
            )
            
            candidate_0_1_a = Coord(
                x = d0*math.cos(ref_angle_0_1 + rel_target_angle_0_1),
                y = d0*math.sin(ref_angle_0_1 + rel_target_angle_0_1)
            )
            candidate_0_1_b = Coord(
                x = d0*math.cos(ref_angle_0_1 - rel_target_angle_0_1),
                y = d0*math.sin(ref_angle_0_1 - rel_target_angle_0_1)
            )

            return candidate_0_1_a, candidate_0_1_b

        ordered_ref_vals = [val for val in ref_dict.values()]
        ordered_ref_keys = [key for key in ref_dict.keys()]

        d0 = node.found_dist_dict[ordered_ref_keys[0]]
        d1 = node.found_dist_dict[ordered_ref_keys[1]]
        d2 = node.found_dist_dict[ordered_ref_keys[2]]

        candidates_0_1 = get_candidate_positions(ordered_ref_vals[0], ordered_ref_vals[1], d0, d1)
        candidates_0_1 = get_candidate_positions(ordered_ref_vals[0], ordered_ref_vals[1], d0, d1)

        return array
                

    @property
    def center(self) -> Node:
        self._explore_map()
        max_dist = 0
        for node in self.nodes.values():
            if node.edge_dist > max_dist:
                max_dist = node.edge_dist
                center_candidate = node
        return center_candidate

def pt1(map:NodeMap) -> int:
    return map.center.num

def pt2(map:NodeMap, ref_points:dict[int, Coord], target_node) -> int:
    array = map.calc_array(ref_points)
    return map.nodes[target_node].coords

def read_file(input_file:str) -> NodeMap:
    '''read input in'''
    with open(input_file) as f:
        input_lines = f.read().splitlines()

    map = NodeMap()
    for idx, line in enumerate(input_lines):
        start_node_txt, remaining_text = line.split("-")
        conn_nodes = [int(e) for e in remaining_text.split(",")]

        logger.debug("Making line " + str(idx) + " node(s) from file: " + line)
        map.add_node(int(start_node_txt), conn_nodes)

    return map

def read_ref_point_json(path:str):
    with open(path) as f:
        raw_ref_point_dict = json.load(f)
    return {int(key):Coord(*val) for key, val in raw_ref_point_dict.items()}

def get_args(args:Optional[list[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument(dest = 'input_lines')
    parser.add_argument(dest = 'ref_point_path')
    if args:
        return parser.parse_args(args)
    else:
        return parser.parse_args()

def main():
    args = get_args()
    map = read_file(args.input_lines)
    ref_points = read_ref_point_json(args.ref_point_path)
    
    ans1 = pt1(map)
    print(ans1)
    ans2 = pt2(map, ref_points, 2026)
    print(ans2)

if __name__ == "__main__":
    main()