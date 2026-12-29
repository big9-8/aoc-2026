import argparse
from typing import Optional, Self, NamedTuple
import logging 
import sys
import pandas as pd
import json
from functools import cached_property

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
        self.coords:Optional[Coord] = None

    def __repr__(self):
        conn_nums = ", ".join([str(n.num) for n in self.connections])
        return f"Node {self.num}. Currently connected to nodes: {conn_nums}"

    def add_connection(self, node):
        if node not in self.connections:
            self.connections.append(node)

    @property
    def is_edge(self):
        return len(self.connections) < 4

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
        logger.info('Propogating edges of map inward...')
        for node in self.nodes.values():
            if node.is_edge:
                node.propagate_edge(0)
                break

    def calc_array(self, ref_dict:dict[int,Coord]):
        logger.info('Calculating coordinates of all nodes using the following reference points:')
        for ref_num, ref_coords in ref_dict.items():
            logger.info(f'Node {str(ref_num)} at: [{str(ref_coords.x)}, {str(ref_coords.y)}]')

        def _get_data_col_name(num:int):
            return 'node'+str(num)+'_dist'

        logger.info('Calculating distance from all nodes to each reference point...')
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

        logger.info('Calculating coordinates...')
        # WE'RE NOT DOING MATH STOP IT
        # for each row, you have node num, dist from each ref point
        all_possible_points:dict[int, list[Coord]] = {} # node_num:[possible coords]
        for idx, row in dist_df.iterrows():
            # iterating over each reference point
            all_circle_points = []
            for ref_node_num, ref_node_coord in ref_dict.items():

                # draws points on a circle, counterclockwise, where each list(range()) is one quadrant
                d = row[_get_data_col_name(ref_node_num)]
                dx_list = list(range(d,0,-1)) + list(range(0,-d,-1)) + list(range(-d,0)) + list(range(0,d))
                dy_list = list(range(0,d)) + list(range(d,0,-1)) + list(range(0,-d,-1)) + list(range(-d,0))

                if not dx_list: dx_list = [0]
                if not dy_list: dy_list = [0]

                all_circle_points.append(
                    # make a set where each element is a coordinate that is this row's target node's distance away fom the ref point
                    set([
                        Coord(ref_node_coord.x + dx, ref_node_coord.y + dy) 
                        for dx, dy in zip(dx_list, dy_list)
                    ])
                )

            # if one point satisfies all reference distances, we have a winner
            found_points = set.intersection(*all_circle_points)
            
            if len(found_points) == 1:
                self.nodes[row["node_num"]].coords = list(found_points)[0]  
            elif len(found_points) > 1:
                # I'm tired.
                # We're getting multiple results, I think because these "circles" are diamonds bc manhattan dist, and sometimes share an entire edge
                # If we get an inconclusive answer, save all possible answers to dict[node_num:[possible values]]
                # At the end of this loop of df, loop through the dict
                # for each node, remove any of the possible coords that are already taken. if there is only one not already taken, set it as this nodes coord and remove the node from unresolved dict
                # continue looping though until all dict is empty (meaning all were resolved) OR if you want to be fancy and error-catch, we have a full loop through without any updates to the dict
                # I think while updated and dict not empty: for dict_loop: if needs update: updated=True; do the update
                all_possible_points[row["node_num"]] = found_points
            else:
                raise ValueError("Could not resolve coordinates for this row. Node " + str(row["node_num"]) + " failed round 1")

        if len(all_possible_points.keys()) > 0:
            logger.info('Ambiguous points found, trying to resolve again...')
            taken_values = [n.coords for n in self.nodes.values() if n.coords]
            updated = True
            # if we're out of ambiguous nodes, we done
            while len(all_possible_points.keys()) > 0:
                logger.info(f'Remaining unresolved points: {len(all_possible_points.keys())}')
                updated = False
                for node_num, possible_points in all_possible_points.items():
                    # if the coordinate has been filled we can't use it again. removing it counts as an update
                    all_possible_points[node_num] = all_possible_points[node_num] - set(taken_values)
                    if all_possible_points[node_num] != possible_points: 
                        updated = True

                    # if there's only one candidate left we have a winner
                    if len(all_possible_points[node_num]) == 1:
                        solved_point = all_possible_points[node_num].pop()
                        updated = True
                        taken_values.append(solved_point)
                        self.nodes[node_num].coords = solved_point
                    else:
                        # if not, maybe we can try looking at this node's connections and see if they have been resolved?
                        connected_coords = [n.coords for n in self.nodes[node_num].connections if n.coords]
                        if connected_coords:
                            finder_keeper = {
                                # check if any is one point away x or y +-1 from all connected coords
                                possible_point :
                                all([
                                    [
                                        Coord(possible_point.x-1, possible_point.y) == coord,
                                        Coord(possible_point.x+1, possible_point.y) == coord,
                                        Coord(possible_point.x, possible_point.y-1) == coord,
                                        Coord(possible_point.x, possible_point.y+1) == coord,
                                    ].count(True) == 1
                                    for coord in connected_coords
                                ])
                                for possible_point in all_possible_points[node_num]
                            }

                            if list(finder_keeper.values()).count(True) == 1:
                                for coord, is_solution in finder_keeper.items():
                                    if is_solution:
                                        updated = True
                                        # taken_values.append(coord)
                                        self.nodes[node_num].coords = coord
                                        break

                    # no candidates remaining means we failed
                    if len(all_possible_points[node_num]) == 0 and not self.nodes[node_num].coords:
                        raise ValueError("Could not resolve coordinates for Node " + str(node_num) + ". Failed round 2")

                if not updated:
                    raise ValueError("No progress made on ambiguous points this loop. Exiting.")

                # remove anything with coords, that means we found it
                new_possible_points = {key: val for key, val in all_possible_points.items() if not self.nodes[key].coords}
                all_possible_points = new_possible_points

    @property
    def center(self) -> Node:
        logger.info('Calculating center node of map...')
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
    map.calc_array(ref_points)
    return map.nodes[target_node].coords

def read_file(input_file:str) -> NodeMap:
    '''read input in'''
    with open(input_file) as f:
        input_lines = f.read().splitlines()

    logger.info('Creating Map from file...')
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
    ans2 = pt2(map, ref_points, 2026)
    print(ans1)
    print(ans2)

if __name__ == "__main__":
    main()